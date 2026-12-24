

from fastapi import FastAPI, HTTPException, Request, BackgroundTasks
import secrets
import uuid

from app.models.provider import ProviderRegistrationRequest

from app.services.openbao import (
    get_provider,
    register_provider
)

from app.services.github import (
    get_github_login_url,
    exchange_github_code,
    get_github_profile
)

from app.workers.test_worker import jobs, process_token_request

oauth_states = {}
registered_providers = {}

app = FastAPI(
    title="Integration Aggregator",
    description="OAuth Integration Aggregator API",
    version="1.0.0"
)


@app.get("/")
async def root():
    return {
        "message": "Integration Aggregator API is running"
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy"
    }


@app.get("/auth/github/login")
async def github_login(user_id: str):
    state = secrets.token_urlsafe(32)

    oauth_states[state] = {
        "provider": "github",
        "user_id": user_id
    }

    return await get_github_login_url(state)



@app.get("/auth/github/callback")
async def github_callback(code: str, state: str):

    oauth_data = oauth_states.pop(state, None)

    if not oauth_data:
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired OAuth state"
        )

    if oauth_data["provider"] != "github":
        raise HTTPException(
            status_code=400,
            detail="Unsupported provider callback"
        )

    return await exchange_github_code(
        code,
        oauth_data["user_id"]
    )



@app.get("/integrations/github/users/{user_id}/profile")
async def github_profile(user_id: str):
    return await get_github_profile(user_id)


@app.post("/providers")
async def create_provider(
    request: ProviderRegistrationRequest
):
    await register_provider(
        name=request.name,
        provider=request.provider,
        client_id=request.client_id,
        client_secret=request.client_secret
    )
    registered_providers[request.name] = request.provider

    return {
        "message": "Provider registered successfully",
        "provider": request.name
        
        
    }

@app.get("/providers")
async def list_providers():
    return {
        "providers": list(registered_providers.keys())
    }

@app.post("/providers/{provider}/users/{user_id}/connect")
async def connect_provider(provider: str, user_id: str):

    provider = provider.lower()

    provider_config = await get_provider(provider)

    if not provider_config:
        raise HTTPException(
            status_code=404,
            detail="Provider not registered in OpenBao"
        )

    state = secrets.token_urlsafe(32)

    oauth_states[state] = {
        "provider": provider,
        "user_id": user_id
    }

    return await get_github_login_url(state)


@app.get("/debug/provider/{name}")
async def debug_provider(name: str):
    result = await get_provider(name)

    return {
        "provider_name": name,
        "provider_config": result
    }


@app.post("/providers/{provider}/users/{user_id}/token", status_code=202)
async def request_token(
    provider: str,
    user_id: str,
    background_tasks: BackgroundTasks
):
    provider = provider.lower()

    if provider != "github":
        raise HTTPException(
            status_code=400,
            detail="Unsupported provider"
        )

    job_id = str(uuid.uuid4())

    jobs[job_id] = {
        "job_id": job_id,
        "user_id": user_id,
        "provider": provider,
        "status": "pending",
        "result": None,
        "error": None
    }

    background_tasks.add_task(
        process_token_request,
        job_id,
        user_id,
        provider
    )

    return {
        "message": "Token retrieval request accepted",
        "job_id": job_id,
        "status": "pending"
    }

@app.get("/jobs/{job_id}")
async def get_job_status(job_id: str):

    job = jobs.get(job_id)

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    return job
