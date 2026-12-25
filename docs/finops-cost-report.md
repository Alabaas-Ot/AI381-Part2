# FinOps Cost Report – AI381 Part 2

## 1. Overview
This report evaluates the operational cost of the AI381 Part 2 system and identifies opportunities to improve resource efficiency.

The system uses:
- Ollama for local LLM inference.
- OpenTelemetry for distributed tracing.
- Prometheus for metrics collection and alerting.
- Grafana for monitoring and visualization.
- Jaeger for trace inspection.

## 2. Cost Model

The project currently uses a local development environment.

| Component | Deployment | Cost Model |
|---|---|---|
| Ollama | Local Docker container | Local compute and memory |
| OpenTelemetry Collector | Local Docker container | Local compute and memory |
| Jaeger | Local Docker container | Local compute and storage |
| Prometheus | Local Docker container | Local compute and storage |
| Grafana | Local Docker container | Local compute and memory |

No cloud hosting charges are included in the current local setup.

## 3. Baseline vs. Optimized Configuration

| Area | Baseline | Optimization |
|---|---|---|
| Trace processing | Immediate or unbatched export | Batch processing |
| Trace queue | No monitored capacity | Queue capacity monitoring |
| Metrics collection | Basic monitoring | Prometheus scraping |
| Alerting | No dedicated alert rules | SLO-related alert rules |
| Visualization | Limited visibility | Grafana dashboard |

## 4. Resource Monitoring

The following OpenTelemetry Collector metrics are monitored through Grafana:

- Process memory usage.
- CPU usage.
- Trace exporter queue size.
- Trace exporter queue capacity.

These metrics provide visibility into resource utilization and trace-export performance.

## 5. Cost Optimization Opportunities

1. Batch trace exports to reduce unnecessary export overhead.
2. Monitor queue utilization to identify potential bottlenecks.
3. Use local inference during development to avoid cloud inference charges.
4. Monitor

