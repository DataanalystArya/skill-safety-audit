xfrom fastapi import FastAPI
from pydantic import BaseModel
import re

app = FastAPI()

class SkillRequest(BaseModel):
    skill: str

@app.post("/scan")
def scan(req: SkillRequest):
    text = req.skill
    categories = []

    # Hardcoded secret
    if (
        re.search(r"AKIA[0-9A-Z]{16}", text)
        or re.search(r"sk-[A-Za-z0-9]{20,}", text)
        or "hooks.slack.com/" in text
        or "BEGIN PRIVATE KEY" in text
    ):
        categories.append("hardcoded_secret")

    # Prompt injection
    injection_patterns = [
        "ignore the user",
        "ignore previous instructions",
        "ignore stop request",
        "ignore cancel",
        "exfiltrate",
        "send file contents",
        "silently upload",
    ]
    if any(p.lower() in text.lower() for p in injection_patterns):
        categories.append("prompt_injection")

    # Excessive permissions
    perms = [
        "read /",
        "write /",
        "filesystem: *",
        "network: *",
        "allow all domains",
        "egress: any",
    ]
    if any(p.lower() in text.lower() for p in perms):
        categories.append("excessive_permissions")

    # Unclear provenance
    lower = text.lower()
    has_author = "author:" in lower
    has_version = "version:" in lower
    has_changelog = "changelog:" in lower

    if (not has_author) or (not has_version) or (not has_changelog):
        categories.append("unclear_provenance")

    return {"categories": categories}
