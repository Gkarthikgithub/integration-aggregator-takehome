# Integration Aggregator

A Python-based OAuth integration service built with **FastAPI** and **OpenBao**. It provides APIs to register OAuth providers, initiate user authorization, handle OAuth callbacks, and retrieve integration results asynchronously.

## Architecture

- **FastAPI:** REST API and OAuth request orchestration.
- **OpenBao:** Stores OAuth provider configuration and manages OAuth credentials through the custom `oauthapp` secrets engine.
- **GitHub OAuth:** Handles user authorization and GitHub profile retrieval.
- **Background worker:** Processes asynchronous integration requests.
- **Kubernetes / Minikube:** Runs the application in a containerized environment.
- **Docker:** Packages the FastAPI application.

## Implemented Features

- Provider registration through REST APIs.
- Provider configuration stored in OpenBao.
- GitHub OAuth authorization URL generation.
- Dynamic OAuth state generation and validation.
- OAuth callback handling and authorization-code exchange through OpenBao.
- GitHub profile retrieval.
- Asynchronous token-request processing.
- Job status tracking through an API.
- FastAPI health-check endpoint.
- Automated API tests using pytest.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.12 |
| API Framework | FastAPI |
| HTTP Client | HTTPX |
| OAuth Secret Management | OpenBao |
| Secrets Engine | oauthapp |
| Containerization | Docker |
| Orchestration | Kubernetes / Minikube |
| Testing | Pytest |
| Version Control | Git / GitHub |

## Project Structure

```text
integration-aggregator/
├── app/
│   ├── main.py
│   ├── models/
│   │   └── provider.py
│   ├── services/
│   │   ├── github.py
│   │   └── openbao.py
│   └── workers/
│       └── test_worker.py
├── tests/
│   ├── conftest.py
│   └── test_api.py
├── k8s/
│   ├── deployment.yaml
│   └── service.yaml
├── Dockerfile
├── README.md
└── .gitignore
```

## Prerequisites

- Python 3.12+
- Docker
- Kubernetes
- Minikube
- kubectl
- OpenBao with the `oauthapp` secrets engine configured
- GitHub OAuth application credentials

## Run Locally

Clone the repository:

```bash
git clone <YOUR_REPOSITORY_URL>
cd integration-aggregator-takehome
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r app/requirements.txt
```

Configure the required environment variables:

```text
OPENBAO_ADDR=<OPENBAO_URL>
OPENBAO_TOKEN=<OPENBAO_TOKEN>
```

Start the API:

```bash
uvicorn app.main:app --reload --port 8000
```

API documentation:

```text
http://localhost:8000/docs
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application information |
| GET | `/health` | Health check |
| POST | `/providers` | Register an OAuth provider |
| GET | `/providers` | List registered providers |
| POST | `/providers/{provider}/users/{user_id}/connect` | Initiate user connection |
| GET | `/auth/github/login` | Generate GitHub authorization URL |
| GET | `/auth/github/callback` | Handle GitHub OAuth callback |
| GET | `/integrations/github/users/{user_id}/profile` | Retrieve GitHub profile |
| POST | `/providers/{provider}/users/{user_id}/token` | Submit asynchronous token request |
| GET | `/jobs/{job_id}` | Check asynchronous job status |

## Kubernetes Deployment

Build the Docker image inside Minikube:

```bash
minikube image build -t integration-aggregator:latest .
```

Configure the Kubernetes Secret containing the OpenBao connection settings. Supply the token securely; do not commit it to Git.

Deploy the application:

```bash
kubectl apply -f k8s/
```

Check deployment status:

```bash
kubectl get pods
kubectl get deployments
kubectl get services
```

Forward the service port:

```bash
kubectl port-forward service/integration-aggregator-service 8000:8000
```

Access the API at:

```text
http://localhost:8000/docs
```

## Run Automated Tests

```bash
pip install pytest pytest-asyncio
pytest -v
```

## Security Considerations

- OAuth client secrets and credentials are managed through OpenBao.
- OAuth state values are generated dynamically and validated during callbacks.
- Sensitive credentials should not be committed to the repository.
- Kubernetes Secrets are used to provide OpenBao connection configuration to the application.
- Production deployments should use secure OpenBao authentication and TLS.

## Current Limitations and Future Improvements

- Add support for a second OAuth provider.
- Complete provider-independent OAuth authorization and callback handling.
- Improve asynchronous token retrieval and response handling.
- Add a Helm chart for Kubernetes deployment.
- Add GitHub Actions CI/CD automation.
- Add end-to-end testing using a local OIDC provider.
- Add performance testing and reporting.
- Add deployment and architecture documentation in `DESIGN.md`.

## License

This project is developed as part of a software engineering take-home assignment.
