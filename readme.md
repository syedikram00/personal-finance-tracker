# Personal Finance Tracker

A FastAPI-based expense tracking application with a simple web dashboard, built as an end-to-end DevOps learning project. This repo demonstrates a complete pipeline from local development to a fully containerized, orchestrated deployment — covering CI/CD, containerization, and Kubernetes.

## Architecture

```
Developer Push
      │
      ▼
GitHub Actions (CI/CD)
  ├─ Run pytest suite
  ├─ Build Docker image
  └─ Push image to GitHub Container Registry (ghcr.io)
      │
      ▼
Kubernetes Cluster (kind)
  ├─ Deployment (2 replicas of the app)
  ├─ Service (ClusterIP, internal routing)
  └─ Ingress (NGINX Ingress Controller)
      │
      ▼
   End User (HTTP request via Ingress)
```

## Tech Stack

| Layer | Tool |
|---|---|
| Application | Python, FastAPI |
| Frontend | Jinja2 templates, HTML/CSS |
| Testing | Pytest |
| Containerization | Docker |
| CI/CD | GitHub Actions |
| Container Registry | GitHub Container Registry (ghcr.io) |
| Orchestration | Kubernetes (via kind) |
| Ingress | NGINX Ingress Controller |

## Features

- Web dashboard for logging and viewing expenses, with running total
- REST API for programmatic access to expenses
- `/health` endpoint for health checks (used for readiness in Kubernetes)
- Automated testing on every push
- Automated Docker image build and publish on every push
- Deployed to a local Kubernetes cluster with proper Ingress-based routing (no reliance on `kubectl port-forward` for access)
- Verified rolling updates: a UI code change was built, published via CI, and rolled out to running pods with zero downtime

## Routes

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Web dashboard — view expenses and running total |
| POST | `/add` | Add an expense via the dashboard form |
| GET | `/health` | Returns application health status |
| POST | `/expenses` | Add a new expense (JSON API) |
| GET | `/expenses` | List all expenses (JSON API) |

## Project Structure

```
personal-finance-tracker/
├── app/
│   └── main.py              # FastAPI application (routes + logic)
├── templates/
│   └── index.html           # Dashboard UI (Jinja2 template)
├── static/
│   └── style.css            # Dashboard styling
├── tests/
│   └── test_main.py         # Pytest test suite
├── k8s/
│   ├── deployment.yml       # Kubernetes Deployment
│   ├── service.yml          # Kubernetes Service
│   └── ingress.yml          # Kubernetes Ingress
├── Dockerfile
├── requirements.txt
├── .github/
│   └── workflows/
│       └── ci.yml           # GitHub Actions CI/CD pipeline
└── README.md
```

## Running Locally

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Visit `http://localhost:8000/` for the dashboard, or `http://localhost:8000/docs` for interactive API documentation.

## Running Tests

```bash
python -m pytest tests/test_main.py
```

## Running with Docker

```bash
docker build -t personal-finance-tracker .
docker run -p 8000:80 personal-finance-tracker
```

Visit `http://localhost:8000/` to see the dashboard, or test the API directly:
```bash
curl http://localhost:8000/health
```

## CI/CD Pipeline

On every push to `master`, GitHub Actions automatically:
1. Checks out the code
2. Sets up Python and installs dependencies
3. Runs the pytest suite
4. Builds the Docker image
5. Pushes the image to `ghcr.io/<owner>/personal-finance-tracker:latest`

See [`.github/workflows/ci.yml`](.github/workflows/ci.yml) for the full workflow.

## Deploying to Kubernetes (kind)

**1. Create a kind cluster with Ingress-ready port mappings:**

```bash
kind create cluster --name finance-cluster --config kind-config.yaml
```

`kind-config.yaml`:
```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
- role: control-plane
  extraPortMappings:
  - containerPort: 80
    hostPort: 80
    protocol: TCP
  - containerPort: 443
    hostPort: 443
    protocol: TCP
```

**2. Deploy the app:**

```bash
kubectl apply -f k8s/deployment.yml
kubectl apply -f k8s/service.yml
```

**3. Install the NGINX Ingress Controller (kind-specific manifest):**

```bash
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/refs/heads/main/deploy/static/provider/kind/deploy.yaml

kubectl wait --namespace ingress-nginx \
  --for=condition=ready pod \
  --selector=app.kubernetes.io/component=controller \
  --timeout=120s
```

**4. Apply the Ingress rule:**

```bash
kubectl apply -f k8s/ingress.yml
```

**5. Access the app:**

```bash
curl http://localhost/
```
Or open `http://localhost/` in a browser to see the dashboard.

## Demonstrating a Rolling Update

To simulate a real deployment update:

1. Make a code change (e.g., to `app/main.py` or the templates)
2. Push to `master` — GitHub Actions automatically tests, builds, and publishes a new image to `ghcr.io`
3. Trigger a rollout on the running cluster:
   ```bash
   kubectl rollout restart deployment finance-tracker-app-deployment
   ```
4. Watch pods update with zero downtime:
   ```bash
   kubectl get pods -w
   ```

This was tested end-to-end: adding the dashboard UI, publishing via CI, and rolling it out to the live cluster without interrupting service.

## What This Project Demonstrates

- Building a REST API with a server-rendered web UI (FastAPI + Jinja2) alongside JSON endpoints
- Writing health checks suitable for container orchestration
- Building a CI/CD pipeline that tests, builds, and publishes container images automatically
- Debugging real Docker networking issues (host binding, port mapping)
- Writing correct Kubernetes manifests (Deployment, Service, Ingress) from scratch
- Understanding and resolving kind-specific networking constraints for Ingress traffic
- Managing GitHub token scopes and permissions for CI/CD workflows
- Performing a zero-downtime rolling update triggered by a real code change, from push to live cluster

## Future Improvements

- Replace in-memory storage with a persistent PostgreSQL database (StatefulSet + PVC) — currently expenses are lost on pod restart
- Externalize configuration using ConfigMaps and Secrets
- Add a CronJob for scheduled monthly expense summaries
- Add horizontal pod autoscaling and resource limits
- Add expense editing/deletion and category-based filtering in the UI
