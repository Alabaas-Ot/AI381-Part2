from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat


class ChurnInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tenure_months: Annotated[int, Field(strict=True, ge=0)]
    monthly_fee: Annotated[FiniteFloat, Field(strict=True, ge=0)]
    support_calls: Annotated[int, Field(strict=True, ge=0)]
    contract: Literal["month-to-month", "one-year", "two-year"]
    internet_service: Literal["fiber", "dsl", "none"]


class AgentRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: str = Field(min_length=1, max_length=2000)
    input_data: ChurnInput | None = None


class ChurnPrediction(BaseModel):
    churn_prediction: Literal[0, 1]
    churn_probability: Annotated[FiniteFloat, Field(ge=0, le=1)]


class ToolCall(BaseModel):
    name: Literal["part1_model"]
    status: Literal["success", "error"]
    result: ChurnPrediction | None = None


class GuardrailResult(BaseModel):
    passed: bool
    pii_detected: bool = False
    prompt_injection_detected: bool = False


class AgentResponse(BaseModel):
    status: Literal["success", "blocked", "error"]
    answer: str
    tool_calls: list[ToolCall] = Field(default_factory=list)
    guardrails: GuardrailResult