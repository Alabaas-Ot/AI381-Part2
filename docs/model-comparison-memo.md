# Model Comparison Memo – AI381 Part 2

## 1. Objective

This memo documents the current LLM configuration, evaluation methodology, and model comparison limitations for the AI381 Part 2 project.

## 2. Current Model

The project currently uses:

| Attribute | Value |
|---|---|
| Model | Qwen 2.5 3B |
| Runtime | Ollama |
| Model Size | 1.9 GB |
| Deployment | Local |
| Model Count Available | 1 |

Only one model was found in the current Ollama environment. Therefore, a direct performance comparison between different LLMs has not yet been conducted.

## 3. Evaluation Dataset

The project uses a Golden Set containing 40 test cases.

| Language | Cases | Percentage |
|---|---:|---:|
| English | 30 | 75% |
| Arabic | 10 | 25% |
| Total | 40 | 100% |

## 4. Evaluation Metrics

The existing evaluation scripts support the following metrics:

- **Class Agreement:** Measures agreement between predicted churn classes and reference classes.
- **Probability MAE:** Measures the mean absolute error between predicted and reference churn probabilities.
- **Exact Reference Agreement:** Measures cases where both class and probability match the reference within the configured tolerance.
- **Tool-Call Success:** Checks whether the Agent successfully invokes the Part 1 model.
- **Guardrail Success:** Checks whether Agent guardrails pass.

## 5. Part 1 vs. Part 2 Evaluation

| Aspect | Part 1 | Part 2 |
|---|---|---|
| Evaluation Target | Churn prediction API | LLM Agent workflow |
| Endpoint | `/predict` | `/api/v1/agent` |
| Class Agreement | Yes | Yes |
| Probability MAE | Yes | Yes |
| Tool Calling | No | Yes |
| Guardrails | No | Yes |
| Language Coverage | Golden Set inputs | Arabic and English |

These are different evaluation targets, not two competing LLM models.

## 6. Limitations

- Only Qwen 2.5 3B is currently available in the local Ollama environment.
- No second-model benchmark results were available.
- No measured latency or token-cost comparison between LLMs is included.
- Golden Set reference agreement does not independently establish real-world prediction accuracy.

## 7. Recommendation

For a future controlled benchmark, evaluate at least one additional LLM using the same Golden Set, hardware, prompts, and evaluation conditions.

Compare:
1. Task success rate.
2. Guardrail pass rate.
3. Tool-call success rate.
4. Response latency.
5. Token usage.
6. Operational cost.

## 8. Conclusion

Qwen 2.5 3B is the currently deployed local LLM for this project. The existing evaluation framework provides a foundation for measuring Agent behavior and prediction consistency.

A quantitative comparison between different LLMs remains future work because only one model is currently available and no second-model benchmark has been conducted.


## 9. Available Model Runtime Measurements

The currently available Ollama model is:

| Attribute | Observed Value |
|---|---|
| Model | qwen2.5:3b |
| Model Size | 1.9 GB |
| Runtime | Ollama |
| Deployment | Local Docker |
| Container CPU Snapshot | 0.01% |
| Container Memory Snapshot | 2.207 GiB |
| Container Memory Limit | 4 GiB |

These are instantaneous Docker container measurements, not model-only benchmark results.

## 10. Benchmark Status and Reproducibility

A second model was not available in the inspected Ollama environment. Therefore, no two-model performance ranking or cost comparison is reported.

A valid future comparison must use:
- The same Golden Set of 40 cases.
- Identical prompts and evaluation settings.
- The same hardware and runtime conditions.
- Repeated measurements for response latency.
- Token usage and resource utilization measurements.
- The same success, agreement, and guardrail metrics.

The Part 1 churn model and Part 2 LLM Agent are different system components and must not be presented as two competing LLMs.

## 11. Final Assessment

The current evaluation framework documents Agent behavior and its interaction with the Part 1 prediction API. Qwen 2.5 3B is the only locally available LLM confirmed during this inspection.

A quantitative comparison between two LLMs remains pending availability of an approved second model and execution of a controlled benchmark.
