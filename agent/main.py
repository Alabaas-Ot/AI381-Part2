import json

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from agent.guardrails import check_input, contains_pii
from agent.llm_client import LLMUnavailable, chat_with_llm
from agent.schemas import (
    AgentRequest,
    AgentResponse,
    ChurnInput,
    ToolCall,
)
from agent.tools import CHURN_TOOL, TOOL_NAME, ToolUnavailable, predict_churn


app = FastAPI(title="Customer Churn Agent", version="1.0.0")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"detail": "Invalid request or input limit exceeded."},
    )


@app.post("/api/v1/agent", response_model=AgentResponse)
async def run_agent(request: AgentRequest):

    guardrails = check_input(request.message)
    tool_calls = []

    if not guardrails.passed:
        return AgentResponse(
            status="blocked",
            answer="Request blocked by input guardrails.",
            guardrails=guardrails,
        )

    if request.input_data is None:
        return AgentResponse(
            status="success",
            answer="Please provide the required customer fields in input_data.",
            guardrails=guardrails,
        )

    messages = [
        {
            "role": "system",
            "content": (
                "You are a customer churn prediction assistant. "
                "Immediately call part1_model using exactly the provided "
                "input_data. Do not invent or change customer values. "
                "Do not explain before calling the tool."
            ),
        },
        {
            "role": "user",
            "content": json.dumps(
                request.model_dump(),
                ensure_ascii=False,
            ),
        },
    ]

    try:
        response = await chat_with_llm(messages, [CHURN_TOOL])
        message = response["message"]
        calls = message.get("tool_calls", [])

        if (
            not isinstance(calls, list)
            or len(calls) != 1
            or not isinstance(calls[0], dict)
        ):
            raise ValueError("Invalid tool call.")

        function = calls[0].get("function")

        if (
            not isinstance(function, dict)
            or function.get("name") != TOOL_NAME
        ):
            raise ValueError("Unauthorized tool.")

        data = ChurnInput.model_validate(function.get("arguments"))

        if data != request.input_data:
            raise ValueError("Tool arguments do not match request.")

        prediction = await predict_churn(data)

        tool_calls.append(
            ToolCall(
                name=TOOL_NAME,
                status="success",
                result=prediction,
            )
        )

        messages.append({
            "role": "assistant",
            "content": "",
            "tool_calls": calls,
        })

        messages.append({
            "role": "tool",
            "tool_name": TOOL_NAME,
            "content": prediction.model_dump_json(),
        })

        messages.append({
            "role": "user",
            "content": (
                "Explain the actual prediction briefly. "
                "Do not change or invent the prediction result."
            ),
        })

        final_response = await chat_with_llm(messages)
        answer = final_response["message"].get("content", "")

        if not isinstance(answer, str):
            raise ValueError("Invalid LLM response.")

        answer = answer.rsplit("</think>", 1)[-1].strip()

        if not answer or "<think>" in answer or len(answer) > 500:
            raise ValueError("Invalid final answer.")

        if contains_pii(answer):
            guardrails.passed = False
            guardrails.pii_detected = True

            return AgentResponse(
                status="blocked",
                answer="Response blocked for privacy protection.",
                tool_calls=tool_calls,
                guardrails=guardrails,
            )

        return AgentResponse(
            status="success",
            answer=answer.strip(),
            tool_calls=tool_calls,
            guardrails=guardrails,
        )

    except ToolUnavailable:
        tool_calls.append(
            ToolCall(name=TOOL_NAME, status="error")
        )

    except (LLMUnavailable, ValidationError, ValueError):
        pass

    return AgentResponse(
        status="error",
        answer="Unable to complete the prediction request.",
        tool_calls=tool_calls,
        guardrails=guardrails,
    )