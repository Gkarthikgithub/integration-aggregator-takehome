import httpx
from fastapi import HTTPException
from .openbao import openbao_request


async def get_github_login_url(state: str):
    response = await openbao_request(
        "POST",
        "oauthapp/auth-code-url",
        json={
            "server": "github",
            "state": state,
            "scopes": ["read:user", "user:email"]
        }
    )

    if response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail="Unable to generate GitHub authorization URL"
        )

    return response.json()


async def exchange_github_code(code: str, user_id: str):
    response = await openbao_request(
        "POST",
        f"oauthapp/creds/{user_id}",
        json={
            "server": "github",
            "code": code
        }
    )

    if response.status_code not in (200, 204):
        raise HTTPException(
            status_code=502,
            detail="GitHub OAuth token exchange failed"
        )

    return {
        "message": "GitHub authentication successful",
        "credentials_stored": True
    }


async def get_github_profile(user_id: str):
    response = await openbao_request(
        "GET",
        f"oauthapp/creds/{user_id}"
    )
    

    if response.status_code != 200:
        raise HTTPException(
            status_code=400,
            detail="Unable to retrieve user credentials"
        )

    data = response.json().get("data", {})
    access_token = data.get("access_token")

    if not access_token:
        raise HTTPException(
            status_code=400,
            detail="Access token not found"
        )

    async with httpx.AsyncClient() as client:
        github_response = await client.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/vnd.github+json"
            }
        )

    github_response.raise_for_status()

    github_profile = github_response.json()

    return {
    "application_user_id": user_id,
    "github_user_id": github_profile.get("id"),
    "github_username": github_profile.get("login")
}