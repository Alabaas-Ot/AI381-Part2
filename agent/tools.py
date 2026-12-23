import os

import httpx

from agent.schemas import ChurnInput, ChurnPrediction


TOOL_NAME = "part1_model"

CHURN_TOOL = {
    "type": "function",
    "function": {
        "name": TOOL_NAME,
        "description": "Predict customer churn using the Part 1 model.",
        "parameters": ChurnInput.model_json_schema(),
    },
}


class ToolUnavailable(Exception):
    pass


async def predict_churn(data: ChurnInput) -> ChurnPrediction:
    url = os.getenv(
        "PART1_API_URL",
        "http://127.0.0.1:8000/predict",
    )

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                url,
                json=data.model_dump(),
            )
            response.raise_for_status()

        return ChurnPrediction.model_validate(response.json())

    except (httpx.HTTPError, ValueError):
        raise ToolUnavailable("Part 1 prediction service unavailable.") from None