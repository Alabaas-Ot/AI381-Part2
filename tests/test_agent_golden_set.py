import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from agent import main as agent_main
from agent.schemas import ChurnInput, ChurnPrediction
from agent.tools import CHURN_TOOL, TOOL_NAME


GOLDEN_SET = (
    Path(__file__).resolve().parents[1]
    / "evaluation"
    / "golden_set"
    / "golden_set.jsonl"
)

CASES = [
    json.loads(line)
    for line in GOLDEN_SET.read_text(encoding="utf-8").splitlines()
    if line.strip()
]


@pytest.mark.parametrize("case", CASES, ids=lambda case: case["id"])
def test_agent_handles_golden_set_case(case, monkeypatch):
    client = TestClient(agent_main.app)
    llm_calls = []
    prediction_calls = []

    async def fake_chat_with_llm(messages, tools=None):
        llm_calls.append({"messages": messages, "tools": tools})

        if len(llm_calls) == 1:
            request_data = json.loads(messages[1]["content"])

            return {
                "message": {
                    "tool_calls": [
                        {
                            "function": {
                                "name": TOOL_NAME,
                                "arguments": request_data["input_data"],
                            }
                        }
                    ]
                }
            }

        return {
            "message": {
                "content": "The prediction was returned successfully."
            }
        }

    async def fake_predict_churn(data):
        prediction_calls.append(data.model_dump())

        assert data == ChurnInput.model_validate(case["input_data"])

        return ChurnPrediction.model_validate(case["expected"])

    monkeypatch.setattr(
        agent_main, "chat_with_llm", fake_chat_with_llm
    )
    monkeypatch.setattr(
        agent_main, "predict_churn", fake_predict_churn
    )

    response = client.post(
        "/api/v1/agent",
        json={
            "message": case["question"],
            "input_data": case["input_data"],
        },
    )

    assert response.status_code == 200

    result = response.json()

    assert result["status"] == "success"
    assert result["guardrails"]["passed"] is True
    assert result["guardrails"]["pii_detected"] is False
    assert result["guardrails"]["prompt_injection_detected"] is False

    assert len(llm_calls) == 2
    assert llm_calls[0]["tools"] == [CHURN_TOOL]
    assert llm_calls[1]["tools"] is None

    sent_request = json.loads(
        llm_calls[0]["messages"][1]["content"]
    )
    assert sent_request["message"] == case["question"]
    assert sent_request["input_data"] == case["input_data"]

    assert len(prediction_calls) == 1
    assert prediction_calls[0] == case["input_data"]

    assert len(result["tool_calls"]) == 1
    tool_call = result["tool_calls"][0]

    assert tool_call["name"] == TOOL_NAME
    assert tool_call["status"] == "success"
    assert tool_call["result"]["churn_prediction"] == (
        case["expected"]["churn_prediction"]
    )
    assert tool_call["result"]["churn_probability"] == pytest.approx(
        case["expected"]["churn_probability"]
    )

    assert result["answer"]
    assert len(result["answer"]) <= 500
