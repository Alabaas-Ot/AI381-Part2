# FinOps Cost Report – AI381 Part 2

## 1. Overview

This report evaluates resource utilization, monitoring overhead, and operational cost considerations for the AI381 Part 2 system.

The current environment uses local Docker containers for:
- Ollama local LLM inference.
- OpenTelemetry Collector for telemetry processing.
- Jaeger for distributed trace inspection.
- Prometheus for metrics collection and alerting.
- Grafana for monitoring and visualization.

No cloud hosting or external inference charges are included in this local deployment.

## 2. Cost Model

| Component | Deployment | Cost Model |
|---|---|---|
| Ollama | Local Docker | Host CPU, RAM, and storage |
| OpenTelemetry Collector | Local Docker | Host CPU and RAM |
| Jaeger | Local Docker | Host CPU, RAM, and storage |
| Prometheus | Local Docker | Host CPU, RAM, and storage |
| Grafana | Local Docker | Host CPU, RAM, and storage |

The current deployment has no measured monetary cloud cost. Actual financial cost depends on host hardware, electricity, storage, and any future cloud migration.

Local inference avoids external per-token API charges, but it still consumes local compute, memory, storage, and electricity.

## 3. Resource Utilization Snapshot

An initial Docker resource snapshot was collected using `docker stats --no-stream`.

| Container | CPU Usage | Memory Usage | Memory Limit |
|---|---:|---:|---:|
| ai381-llm | 0.01% | 2.207 GiB | 4 GiB |
| ai381-otel-collector | 0.24% | 39.25 MiB | 7.695 GiB |
| ai381-jaeger | 0.05% | 19.35 MiB | 7.695 GiB |
| ai381-prometheus | 1.07% | 112.9 MiB | 7.695 GiB |
| ai381-grafana | 5.32% | 650.3 MiB | 7.695 GiB |

These values represent one instantaneous observation, not average utilization or peak load.

The Ollama container showed the highest memory usage in this snapshot.

## 4. Prometheus Scrape Interval Optimization

A configuration optimization was applied to reduce Prometheus scraping frequency.

| Setting | Before | After |
|---|---:|---:|
| Global scrape interval | 15 seconds | 30 seconds |
| Scrape frequency | 4 scrapes/minute per target | 2 scrapes/minute per target |
| Expected reduction in scheduled scrape frequency | - | 50% |

The updated configuration was validated using `promtool check config`, which confirmed that the Prometheus configuration and all four alert rules were syntactically valid.

The running Prometheus configuration was also inspected through its status API. The active configuration reported a `30s` scrape interval for all three jobs:
- prometheus
- otel-collector
- api-probe

### Preliminary Resource Measurements

Prometheus resource usage was sampled six times before and after the configuration change.

| Metric | Before | After |
|---|---:|---:|
| Average CPU | 1.06% | 0.66% |
| Observed average memory | 80.34 MiB | 55.46 MiB |
| Number of samples | 6 | 6 |

The observed CPU readings were lower after the change. However, these measurements are preliminary rather than a controlled benchmark.

The Prometheus container was recreated between measurements, and the after-measurement session contained interleaved terminal commands. Consequently, container recreation and measurement conditions may have influenced the observed resource values.

The observed differences must not be interpreted as proven resource savings caused exclusively by the scrape interval change.

The confirmed optimization is the 50% reduction in scheduled scrape frequency. Its actual impact on resource consumption requires a controlled repeated benchmark under equivalent conditions.

The trade-off is lower monitoring resolution because metrics are collected less frequently.

## 5. Monitoring and SLO

The observability setup includes:
- OpenTelemetry Collector availability monitoring.
- Trace exporter queue utilization monitoring.
- API health-check availability monitoring.
- API health-check duration monitoring.
- Collector CPU and memory monitoring.
- Prometheus availability monitoring.

Four alert rules are defined and were successfully validated using `promtool`.

Previously observed runtime verification showed:
- Prometheus and API Probe targets were UP.
- The OpenTelemetry Collector target was DOWN because Docker DNS resolution failed for `ai381-otel-collector`.
- `OpenTelemetryCollectorDown` was firing.
- The other observed alert rules were inactive.

The Collector connectivity issue is documented as a runtime limitation and was not addressed by changing another team's service configuration.

The API probe measures synthetic `/health` request availability and duration. It does not represent the latency or error rate of all production API requests.

The Grafana dashboard contains eight panels covering Prometheus availability, Collector resource usage, trace queue utilization and API health-check metrics.

LLM token usage and model drift monitoring remain incomplete because verified metric sources for these measurements have not been established.

## 6. Cost Optimization Opportunities

1. Use batch trace export to reduce export overhead.
2. Monitor trace queue utilization to identify bottlenecks.
3. Use local inference during development to avoid external API charges.
4. Track Ollama memory utilization during representative workloads.
5. Review Prometheus retention and scrape intervals to manage monitoring overhead and storage.
6. Collect repeated resource measurements under equivalent workloads before claiming optimization savings.
7. Monitor LLM token consumption when reliable token metrics become available.

## 7. Measurement Limitations

- The initial full-container resource snapshot represents one point in time.
- The Prometheus before-and-after measurements were not performed under fully controlled equivalent conditions.
- The Prometheus container was recreated between measurements.
- No electricity or hardware depreciation cost has been calculated.
- No cloud deployment cost is included.
- The API probe measures synthetic health-check behavior, not all production API traffic.
- OpenTelemetry Collector connectivity was affected by a Docker DNS resolution issue.
- LLM token and drift metrics are not yet verified.
- The scrape interval change reduces scheduled collection frequency but does not establish a measured monetary saving.

## 8. Conclusion

The project has established a local observability foundation and collected initial resource utilization measurements.

A Prometheus scrape interval optimization from 15 seconds to 30 seconds was implemented and verified in the running configuration. This reduces scheduled metric collection frequency by 50%, with a corresponding trade-off in monitoring resolution.

Preliminary Docker statistics showed lower Prometheus CPU and memory readings after the change. However, the measurements were not sufficiently controlled to attribute the differences exclusively to the configuration change.

No unsupported monetary savings or definitive resource-reduction percentages are claimed.

Further controlled measurements under equivalent workloads are required to quantify actual resource savings and estimate financial impact.
