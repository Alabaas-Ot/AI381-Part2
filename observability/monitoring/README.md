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

The OpenTelemetry Collector target may report `DOWN` if its container is unavailable or cannot be resolved through Docker DNS. This limitation must be investigated within the LLM/serving integration scope.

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

Runtime verification confirmed:

- API Probe metrics endpoint is reachable.
- API Probe successfully checks the API health endpoint.
- Prometheus successfully scrapes the API Probe.
- Prometheus successfully scrapes itself.
- Grafana dashboard loads and displays eight panels.
- Four SLO alert rules are loaded and evaluated.

Current limitation:

The OpenTelemetry Collector target was observed as `DOWN` because Prometheus could not resolve `ai381-otel-collector` through Docker DNS.

Consequently, `OpenTelemetryCollectorDown` was observed as firing.

The following metrics were not available in the verified Prometheus metric set:

- LLM token usage.
- Model drift metrics.
- Complete API Golden Signals, including actual request rate, request latency, error rate, and saturation.

These metrics are documented as unavailable rather than represented using fabricated data.

## 9. Important Notes

- Do not modify services owned by other team members when troubleshooting observability.
- The API Probe provides synthetic health-check evidence only.
- Dashboard panels should only represent metrics that are actually exposed and scraped.
- Runtime evidence should be rechecked after configuration or deployment changes.

