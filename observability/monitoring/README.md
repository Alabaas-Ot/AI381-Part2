# AI381 Observability & Monitoring Runbook

## 1. Overview

This directory contains the monitoring and observability configuration for AI381 Part 2.

The monitoring stack includes:
- Prometheus for metrics collection and alert evaluation.
- Grafana for dashboards and visualization.
- API Probe for synthetic API health monitoring.
- SLO alert rules for monitoring service availability and health.

## 2. Docker Networks

The monitoring services use two Docker networks:

- `ai381-observability`: connects Prometheus, Grafana, and API Probe.
- `mlops-assignment2_default`: allows API Probe to reach the existing API service.

The API Probe checks the API health endpoint at:

`http://api:8000/health`

The monitoring stack expects these networks and the `grafana-data` volume to exist before startup.

## 3. Start Monitoring Services

From the repository root, verify the required networks:

```bash
docker network ls
```

Verify the Grafana volume:

```bash
docker volume ls
```

Start the monitoring stack:

```bash
docker compose -f observability/monitoring/docker-compose.yml up -d --build
```

Check service status:

```bash
docker ps
```

Expected monitoring containers:

- `ai381-prometheus`
- `ai381-grafana`
- `ai381-api-probe`

## 4. API Probe Verification

Check the probe metrics:

```bash
curl -s http://localhost:9108/metrics
```

Important metrics:

- `api_probe_success`: indicates whether the API health check succeeds.
- `api_probe_duration_seconds`: measures synthetic health-check duration.
- `api_probe_checks_total`: counts successful and failed health checks.

A successful probe should report:

`api_probe_success 1`

Note: Probe duration represents the synthetic `/health` check, not actual API request latency.

## 5. Prometheus Verification

Prometheus UI:

`http://localhost:9090`

Check active scrape targets:

`http://localhost:9090/api/v1/targets`

Expected targets include:

- Prometheus
- API Probe
- OpenTelemetry Collector

The API Probe and Prometheus targets should report `UP`.

The OpenTelemetry Collector target may report `DOWN` if its container is unavailable or cannot be resolved through Docker DNS. This limitation should be coordinated with the owner of the OpenTelemetry Collector service. No changes to the Collector configuration were made as part of this observability work.

## 6. Grafana Dashboard

Grafana UI:

`http://localhost:3000`

The provisioned dashboard is:

`AI381 Observability Dashboard`

The active dashboard contains eight panels:

1. Prometheus Availability
2. OpenTelemetry Collector Memory Usage
3. OpenTelemetry Collector CPU Usage
4. OpenTelemetry Traces Queue Size
5. OpenTelemetry Export Queue Capacity
6. API Health Status
7. API Health Check Duration
8. API Health Check Results

Dashboard provisioning uses the active classic dashboard JSON file.

Archived dashboard versions are stored under:

`grafana/archive/`

They are intentionally kept outside the provisioning directory.

## 7. SLO Alerts

Alert rules are defined in:

`slo-alerts.yml`

Configured alerts:

- `OpenTelemetryCollectorDown`
- `OpenTelemetryQueueFilling`
- `APIHealthProbeDown`
- `APIHealthProbeLatencyHigh`

Check loaded rules:

`http://localhost:9090/api/v1/rules`

Check active alerts:

`http://localhost:9090/api/v1/alerts`

An inactive alert means its expression is not currently triggering. It does not necessarily indicate a configuration problem.

## 8. Runtime Evidence and Current Limitations

Runtime verification performed on December 30, 2026, confirmed:

- Prometheus is running and its scrape target is UP.
- Grafana is running and the observability dashboard loads successfully.
- The API Probe target is UP and successfully reaches the API health endpoint.
- The latest API Probe result was successful (`api_probe_success = 1`).
- The latest observed API health-check duration was approximately 2.7 ms.
- API Probe counters reported 1,903 successful checks and 4 failed checks.
- API Health Status, API Health Check Duration, and API Health Check Results panels display graphs and values.
- All four SLO alert rules are loaded and evaluated.

### OpenTelemetry Collector Limitation

The OpenTelemetry Collector target was observed as DOWN because Prometheus could not resolve `ai381-otel-collector` through Docker DNS:

`lookup ai381-otel-collector on 127.0.0.11:53: no such host`

The `OpenTelemetryCollectorDown` alert was observed as firing.

Consequently, OpenTelemetry Collector Memory, CPU, and queue metrics returned no data during verification. Their existing dashboard queries were retained because the issue is with metric availability, not a confirmed query error.

### Missing Instrumentation

The following metrics were not available in the verified Prometheus metric set:

- LLM token usage.
- Model drift metrics.
- Complete API Golden Signals, including actual request rate, request latency, error rate, and saturation.

These metrics remain documented as unavailable rather than represented using fabricated data.

The API Probe provides synthetic health-check evidence only; it does not replace instrumentation for actual API traffic.

### Verification Scope

No Agent, LLM serving, Kubernetes, or OpenTelemetry Collector service configuration was changed as part of this verification.
## 9. Important Notes

- Do not modify services owned by other team members when troubleshooting observability.
- The API Probe provides synthetic health-check evidence only.
- Dashboard panels should only represent metrics that are actually exposed and scraped.
- Runtime evidence should be rechecked after configuration or deployment changes.

