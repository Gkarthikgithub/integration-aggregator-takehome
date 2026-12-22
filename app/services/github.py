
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


async def exchange_github_code(code: str):
    response = await openbao_request(
        "POST",
        "oauthapp/creds/local-user",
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


async def get_github_profile():
    response = await openbao_request(
        "GET",
        "oauthapp/creds/local-user"
    )

    if response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve GitHub credentials"
        )

    credentials = response.json()["data"]
    access_token = credentials["access_token"]

    import httpx

    async with httpx.AsyncClient(timeout=30.0) as client:
        github_response = await client.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/vnd.github+json"
            }
        )

    if github_response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail="GitHub profile request failed"
        )

    return github_response.json()
