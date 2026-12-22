
from fastapi import FastAPI, HTTPException, Request
import secrets
from models.provider import ProviderRegistrationRequest
from services.openbao import get_provider
from services.openbao import register_provider

from services.github import (
    get_github_login_url,
    exchange_github_code,
    get_github_profile

)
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
async def github_login():
    state = secrets.token_urlsafe(32)
    oauth_states[state] = True

    return await get_github_login_url(state)


@app.get("/auth/github/callback")
async def github_callback(code: str, state: str):

    if state not in oauth_states:
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired OAuth state"
        )

    # Consume state so it cannot be reused
    del oauth_states[state]

    return await exchange_github_code(code)


@app.get("/integrations/github/profile")
async def github_profile():
    return await get_github_profile()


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


@app.get("/debug/providers")
async def debug_providers():
    return {
        "registered_providers": registered_providers
    }