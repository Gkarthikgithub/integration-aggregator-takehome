
import os
import httpx
from fastapi import HTTPException

OPENBAO_ADDR = os.getenv(
    "OPENBAO_ADDR",
    "http://20.244.10.75:8200"
)

OPENBAO_TOKEN = os.getenv(
    "OPENBAO_TOKEN",
    "dev-only-token"
)


async def openbao_request(method: str, path: str, **kwargs):
    headers = kwargs.pop("headers", {})
    headers["X-Vault-Token"] = OPENBAO_TOKEN

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.request(
            method,
            f"{OPENBAO_ADDR}/v1/{path}",
            headers=headers,
            **kwargs
        )

    return response

async def register_provider(
    name: str,
    provider: str,
    client_id: str,
    client_secret: str
):
    response = await openbao_request(
        "POST",
        f"oauthapp/servers/{name}",
        json={
            "provider": provider.lower(),
            "client_id": client_id,
            "client_secret": client_secret
        }
    )

    print("OpenBao registration status:", response.status_code)
    print("OpenBao registration response:", response.text)

    if response.status_code not in (200, 204):
        raise HTTPException(
            status_code=502,
            detail={
                "openbao_status": response.status_code,
                "openbao_response": response.text
            }
        )

    return True


async def get_provider(name: str):
    response = await openbao_request(
        "GET",
        f"oauthapp/servers/{name}"
    )

    if response.status_code != 200:
        return None

    return response.json().get("data")