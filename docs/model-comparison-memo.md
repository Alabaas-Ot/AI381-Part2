# Model Comparison Memo – AI381 Part 2

## 1. Objective

This memo documents the current LLM configuration, available evaluation evidence, and limitations of the model comparison for the AI381 Part 2 project.

The comparison considers the following dimensions:

- Task quality and evaluation results.
- Arabic-language support and measured performance.
- Response latency.
- Operational cost and resource utilization.
- Model license and usage restrictions.
- Data residency and inference deployment location.

Only verified runtime and evaluation evidence is reported. Missing benchmark results are explicitly identified rather than estimated.

## 2. Current Model Runtime

The inspected local Docker Ollama environment contains one available model.

| Attribute | Observed Value |
|---|---|
| Model | qwen2.5:3b |
| Model Family | Qwen 2.5 |
| Parameter Size | 3.1B |
| Quantization | Q4_K_M |
| Model Size | Approximately 1.9 GB |
| Runtime | Ollama |
| Ollama Version | 0.40.21 |
| Deployment | Local Docker container |
| Container Name | ai381-llm |
| Container Memory Limit | 4 GiB |
| Container CPU Limit | 2 CPU cores |
| Model Count Available | 1 |

The Ollama API confirmed that `qwen2.5:3b` is available and supports completion and tool-related capabilities.

No second model was installed in the inspected Docker Ollama environment.

### Second Model Availability

The project repository contains Kubernetes manifests and documentation referring to `llama3.2:3b`. However, the runtime inspection found:

- No Ollama Deployment in Kubernetes.
- No Ollama Pod or Service in the inspected cluster.
- No active `ollama-llm` Argo CD application.
- No second model available in the inspected Docker Ollama instance.

Therefore, `llama3.2:3b` is documented as a possible model configuration, not as a deployed and benchmarked comparison model.

## 3. Evaluation Dataset

The project contains a Golden Set with 40 test cases.

| Language | Cases | Percentage |
|---|---:|---:|
| English | 30 | 75% |
| Arabic | 10 | 25% |
| Total | 40 | 100% |

The dataset provides a shared test foundation for evaluating Agent behavior across English and Arabic inputs.

The presence of Arabic test cases does not, by itself, demonstrate Arabic-language quality. Actual execution results are required to establish that.

## 4. Evaluation Metrics

The existing evaluation framework supports the following metrics:

- **Class Agreement:** Measures agreement between predicted churn classes and reference classes.
- **Probability MAE:** Measures the mean absolute error between predicted and reference churn probabilities.
- **Exact Reference Agreement:** Measures cases where both the predicted class and probability match the reference within the configured tolerance.
- **Tool-Call Success:** Checks whether the Agent successfully invokes the Part 1 prediction model.
- **Guardrail Success:** Checks whether the Agent's guardrail checks pass.

The evaluator tests the Agent workflow and its interaction with the Part 1 prediction API. It is not a standalone benchmark of an LLM's general language quality.

A model-specific comparison requires running the same Agent evaluation with each model configured separately under controlled conditions.

## 5. Part 1 vs. Part 2 Evaluation

| Aspect | Part 1 | Part 2 |
|---|---|---|
| Evaluation Target | Churn prediction API | LLM Agent workflow |
| Endpoint | `/predict` | `/api/v1/agent` |
| Class Agreement | Yes | Yes |
| Probability MAE | Yes | Yes |
| Tool Calling | No | Yes |
| Guardrails | No | Yes |
| Language Coverage | Prediction inputs | English and Arabic Agent inputs |

Part 1 and Part 2 are different system components and evaluation targets. They must not be presented as two competing LLMs.

## 6. Model Comparison by Required Dimensions

### 6.1 Quality

The Golden Set provides a suitable evaluation structure for measuring prediction consistency and Agent workflow behavior.

However, no completed two-model benchmark is available.

The following results are therefore not reported:

- Comparative task success rate.
- Comparative class agreement.
- Comparative probability MAE.
- Comparative tool-call success.
- Comparative guardrail pass rate.

**Assessment:** Model quality comparison remains unverified.

### 6.2 Arabic Support

The Golden Set contains 10 Arabic cases.

An Arabic inference request was attempted against the local Qwen 2.5 3B runtime. However, the request did not produce a completed response. Ollama logs recorded a failure while waiting for `llama-server` to start, followed by a request timeout.

Consequently:

- No valid Arabic model response was obtained from that test.
- No Arabic quality score can be reported.
- No Arabic response latency can be reported.
- The attempted request must not be counted as a successful Arabic benchmark.

**Assessment:** Arabic performance remains unverified by runtime testing.

### 6.3 Latency

No valid model inference latency benchmark is available.

The attempted inference request ended after a prolonged wait, and the Ollama logs reported a startup timeout. The request duration is not a valid inference latency measurement because a successful model response was not completed.

The Docker CPU and memory snapshots are resource observations, not response-time measurements.

**Assessment:** Comparative inference latency remains unmeasured.

### 6.4 Operational Cost

The current model runs locally through Ollama rather than through a metered external LLM inference API.

This means there is no observed per-token provider billing for the inspected local inference setup.

However, local inference still has operational costs, including:

- Compute resource consumption.
- Memory allocation.
- Storage used by model files.
- Host electricity and infrastructure costs.

No measured cost-per-request or cost-per-token calculation is currently available.

**Assessment:** No external per-token inference charge was observed, but total local operational cost has not been measured.

### 6.5 License

The inspected Qwen 2.5 3B license output identifies the applicable agreement as the **Qwen Research License Agreement**, released September 19, 2024.

Important restrictions include:

- The license grants rights for non-commercial purposes.
- Commercial use requires a separate license.
- Redistribution is subject to the agreement's conditions.
- Required attribution and license notices must be preserved where applicable.
- The agreement includes restrictions concerning outputs used to create, train, fine-tune, or improve distributed AI models.

Accordingly, Qwen 2.5 3B should not be described as having unrestricted commercial-use rights.

For this project, its use is documented as research and academic evaluation, subject to the applicable license terms.

No second model was deployed and inspected, so no second-model license comparison is claimed.

**Assessment:** Qwen's research-license restrictions are identified; comparative licensing remains incomplete.

### 6.6 Data Residency

The inspected Qwen runtime is hosted in a local Docker container.

The model inference endpoint is exposed locally through the Docker host, and no external hosted inference provider was used for the inspected runtime.

This supports describing the current inference setup as local deployment.

However, this observation does not independently establish a complete data-governance or network-isolation guarantee. Other application components and external service integrations must be assessed separately before making broader data-residency claims.

**Assessment:** Local model inference was confirmed; full end-to-end data residency and governance have not been independently audited.

## 7. Available Runtime Resource Measurements

The following observations were collected from the local Ollama container.

| Attribute | Observed Value |
|---|---|
| Container Memory Limit | 4 GiB |
| Container CPU Limit | 2 CPU cores |
| Latest Idle Memory Snapshot | 36.77 MiB |
| Latest Idle CPU Snapshot | 0.00% |
| Model Storage Inside Container | Approximately 1.8 GB |

These values are runtime observations, not peak inference measurements.

The latest low memory snapshot was collected after the unsuccessful inference attempt. It must not be interpreted as the model's memory requirement during successful inference.

An earlier Docker memory snapshot showed higher memory usage, but it was also an instantaneous container measurement rather than a controlled model benchmark.

## 8. Benchmark Execution Limitations

A complete two-model benchmark could not be performed during this inspection.

The main limitations are:

1. Only Qwen 2.5 3B was available in the inspected Docker Ollama environment.
2. The documented Llama 3.2 3B Kubernetes configuration was not deployed in the inspected cluster.
3. No Agent API process was listening on the expected local port `8001`.
4. The existing Golden Set evaluator targets the Agent API rather than directly benchmarking an arbitrary Ollama model.
5. The evaluator does not provide a model override; the Agent must be configured separately for each model.
6. The attempted Qwen inference request timed out during model-server startup, preventing a valid response measurement.
7. No controlled token-usage, latency, or cost measurements were obtained.

The shared runtime was not reconfigured or restarted to force a second-model benchmark, avoiding unnecessary changes to the existing team environment.

## 9. Requirements for a Controlled Future Comparison

A valid comparison should use at least two approved models under identical conditions.

The benchmark should preserve:

- The same Golden Set of 40 cases.
- Identical prompts and evaluation settings.
- The same hardware and resource limits.
- The same Agent workflow and tool definitions.
- Repeated successful inference measurements.
- Consistent token-usage measurement.
- The same quality and guardrail evaluation criteria.

The final comparison should report:

| Dimension | Required Evidence |
|---|---|
| Quality | Task success, class agreement, probability MAE, tool-call success, guardrail success |
| Arabic Support | Successful Arabic test cases and per-language results |
| Latency | Repeated successful response-time measurements |
| Cost | Token usage and measured infrastructure or provider cost |
| License | Official license terms and relevant restrictions |
| Data Residency | Actual inference location and relevant data-flow evidence |

## 10. Final Assessment

Qwen 2.5 3B is the only LLM confirmed as available in the inspected local Docker Ollama environment.

The project already contains a 40-case Golden Set and evaluation logic for assessing Agent behavior and its interaction with the Part 1 churn prediction API.

The inspection also confirmed the local runtime configuration and identified the applicable Qwen Research License restrictions.

However, a completed two-model comparison is not available. Arabic performance, comparative quality, successful inference latency, and operational cost have not been established through controlled benchmarks.

The documented Llama 3.2 3B Kubernetes configuration was not an active deployment during the inspection.

Therefore, the model comparison remains **partially completed**. The current evidence documents the available model, runtime configuration, evaluation methodology, licensing considerations, and specific execution limitations without presenting unverified benchmark results as measured outcomes.
