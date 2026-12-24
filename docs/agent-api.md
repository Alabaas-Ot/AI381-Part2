# Customer Churn Agent API

## Overview

The agent integrates the Qwen3 4B LLM, served through Ollama,
with the Part 1 Customer Churn prediction model using tool calling.

## API Endpoint

POST /api/v1/agent

Local URL: http://127.0.0.1:8001/api/v1/agent

Health check: GET /health

## Request Example

```json
{
  "message": "Predict customer churn and explain the result.",
  "input_data": {
    "tenure_months": 1,
    "monthly_fee": 91.49,
    "support_calls": 4,
    "contract": "month-to-month",
    "internet_service": "fiber"
  }
}
```

## Response Example

The following response was obtained during local end-to-end testing.

```json
{
  "status": "success",
  "answer": "The model predicts churn with a probability of 96.5%.",
  "tool_calls": [
    {
      "name": "part1_model",
      "status": "success",
      "result": {
        "churn_prediction": 1,
        "churn_probability": 0.9649528544351095
      }
    }
  ],
  "guardrails": {
    "passed": true,
    "pii_detected": false,
    "prompt_injection_detected": false
  }
}
```

## Tool Calling

The agent validates the requested tool and its arguments before
sending the customer data to the Part 1 prediction endpoint.

Only the part1_model tool is permitted. Tool arguments must
match the validated input_data.

## Local Setup

Requirements:

- Python 3.12
- Ollama
- Qwen3:4b model
- Running Part 1 prediction service

Install dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Download the LLM:

```bash
ollama pull qwen3:4b
```

### Windows PowerShell Configuration

```powershell
$env:OLLAMA_MODEL = "qwen3:4b"
$env:OLLAMA_BASE_URL = "http://127.0.0.1:11434"
$env:PART1_API_URL = "http://127.0.0.1:8002/predict"
```

### Linux Configuration

```bash
export OLLAMA_MODEL="qwen3:4b"
export OLLAMA_BASE_URL="http://127.0.0.1:11434"
export PART1_API_URL="http://127.0.0.1:8002/predict"
```

Start the agent:

```bash
python -m uvicorn agent.main:app --host 127.0.0.1 --port 8001
```

Swagger UI: http://127.0.0.1:8001/docs

## Guardrails

- PII pattern detection for email addresses and phone-like identifiers.
- Pattern-based prompt injection detection.
- Maximum message length of 2,000 characters.
- Strict customer input schema validation.
- Tool allowlisting and argument validation.
- Output privacy checks.

Pattern-based detection is not comprehensive and does not guarantee
protection against every possible prompt injection or PII format.

## Testing

```bash
pytest -q
ruff check agent tests
```

Local test results: 9 passed.

Automated agent tests use mock responses and do not require
running Ollama or Docker.

## Golden Set Evaluation

The evaluation pipeline can inspect:

- status
- answer
- tool_calls
- tool_calls[].result.churn_prediction
- tool_calls[].result.churn_probability
- guardrails

Invalid requests return HTTP 422. Handled agent failures and
blocked requests return a structured response with status
"error" or "blocked".