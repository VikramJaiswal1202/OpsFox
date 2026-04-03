# SRE Chaos Lab

A local environment for researching Agentic AI and Risk-Aware Remediation.

This lab provides a multi-service containerized environment meant to be intentionally broken using chaos engineering practices. By triggering controlled failures, we can observe the impact on system metrics ("The Golden Signals") in Prometheus/Grafana, and eventually use this as a foundation for Risk-Aware Agents to evaluate and remediate failures autonomously.

## Architecture

- **Frontend**: A Flask application exposing a status UI.
- **Backend**: A FastAPI application performing simulated heavy workloads and caching interactions.
- **Orders DB**: A Redis cache used by the backend.
- **Prometheus & Grafana**: Observability stack pre-provisioned to monitor Request Rate, Error Rate, and Latency.

## Prerequisites
- Docker and Docker Compose
- Python 3.9+ 

## Usage

### 1. Spin up the lab
```bash
docker compose up -d --build
```

### 2. Access the services
- **Frontend UI**: http://localhost:5000
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (Go to Dashboards -> General -> Golden Signals)

### 3. Chaos Engineering

A provided script `chaos_engine.py` allows you to inject failure modes.

**CPU Burn (Backend)**
Maxes out the CPU on the backend container for 60 seconds:
```bash
python chaos_engine.py --burn-cpu
```

**Network Latency (Backend)**
Injects 2000ms delay to the `eth0` interface of the backend container:
```bash
python chaos_engine.py --latency
```

**Error Spike (Frontend)**
Forces the frontend to return `5xx` errors for 50% of incoming requests:
```bash
python chaos_engine.py --error-spike
```

Remove the `--error-spike` by manually editing `.env` to `FORCE_ERROR=false` and running `docker compose up -d frontend`.
