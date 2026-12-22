from pydantic import BaseModel, Field
from typing import List


class OAuthLoginRequest(BaseModel):
    server: str
    scopes: List[str] = Field(default_factory=list)


class OAuthCallbackRequest(BaseModel):
    server: str
    code: str
    state: str


class ProviderRegistrationRequest(BaseModel):
    name: str
    provider: str
    client_id: str
    client_secret: str
