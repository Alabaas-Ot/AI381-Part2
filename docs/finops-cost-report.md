# FinOps Cost Report – AI381 Part 2

## 1. Overview

This report evaluates the resource utilization and operational cost considerations of the AI381 Part 2 system.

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

The current deployment has no measured monetary cloud cost. Actual financial cost depends on the host hardware, electricity, storage, and any future cloud migration.

## 3. Resource Utilization Snapshot

A Docker resource snapshot was collected using `docker stats --no-stream`.

| Container | CPU Usage | Memory Usage | Memory Limit |
|---|---:|---:|---:|
| ai381-llm | 0.01% | 2.207 GiB | 4 GiB |
| ai381-otel-collector | 0.24% | 39.25 MiB | 7.695 GiB |
| ai381-jaeger | 0.05% | 19.35 MiB | 7.695 GiB |
| ai381-prometheus | 1.07% | 112.9 MiB | 7.695 GiB |
| ai381-grafana | 5.32% | 650.3 MiB | 7.695 GiB |

These values represent one instantaneous observation, not average utilization or peak load.

The Ollama container showed the highest memory usage in this snapshot.

## 4. Baseline vs. Optimized Configuration

| Area | Baseline / Initial State | Optimization or Improvement |
|---|---|---|
| Trace export | Unbatched or immediate export | Batch processing configured in the Collector |
| Trace queue | Limited queue visibility | Queue size and capacity monitoring |
| Metrics | Basic service monitoring | Prometheus metrics collection |
| Alerting | Limited alert coverage | Four alert rules defined locally |
| API availability | No dedicated synthetic probe | HTTP health probe exporting Prometheus metrics |
| Visualization | Limited observability | Five-panel Grafana dashboard prepared |
| LLM inference | Local model execution | Local inference avoids external per-token API charges |

The improvements above describe implemented configuration and monitoring capabilities. They do not establish a measured percentage reduction in CPU, memory, latency, or monetary cost.

## 5. Monitoring and SLO

The observability setup includes monitoring for:
- OpenTelemetry Collector availability.
- Trace exporter queue utilization.
- API health-check availability.
- API health-check duration.
- Collector CPU and memory usage.

Four alert rules have been validated in the local rules file. Their activation in the running Prometheus instance remains pending configuration synchronization.

The API probe measures synthetic `/health` request availability and duration. It does not represent the latency or error rate of all production API requests.

## 6. Cost Optimization Opportunities

1. Use batch trace export to reduce export overhead.
2. Monitor trace queue utilization to identify bottlenecks.
3. Use local inference during development to avoid external API charges.
4. Track Ollama memory utilization during representative workloads.
5. Review Prometheus retention and scrape intervals to manage storage usage.
6. Collect repeated resource measurements under equivalent workloads before claiming optimization savings.

## 7. Measurement Limitations

- Docker statistics were collected at one point in time.
- No controlled before-and-after resource benchmark has been completed.
- No electricity or hardware depreciation cost has been calculated.
- No cloud deployment cost is included.
- The API probe measures health-check behavior, not all API traffic.
- Alert rules have been validated locally but are not all confirmed active in Prometheus.

## 8. Conclusion

The project has established a local observability foundation and collected an initial Docker resource utilization snapshot.

The measurements identify Ollama as the largest memory consumer in the observed snapshot. Further controlled workload measurements are required to quantify resource optimization and calculate financial savings.

No unsupported cost-reduction percentage or monetary saving is claimed.
