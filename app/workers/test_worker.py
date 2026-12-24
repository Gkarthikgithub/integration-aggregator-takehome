import uuid
from fastapi import BackgroundTasks
import services 
from services.github import *


# Temporary in-memory job storage
jobs = {}


async def process_token_request(job_id: str, user_id: str, provider: str):
    jobs[job_id]["status"] = "processing"

    try:
        if provider.lower() == "github":
            profile = await get_github_profile(user_id)

            jobs[job_id]["status"] = "completed"
            jobs[job_id]["result"] = {
                "github_username": profile.get("github_username"),
                "github_user_id": profile.get("github_user_id")
            }
        else:
            raise ValueError("Unsupported provider")

    except Exception as exc:
        jobs[job_id]["status"] = "failed"
        jobs[job_id]["error"] = str(exc)
