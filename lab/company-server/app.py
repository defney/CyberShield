import json
import os
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

# ---------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------
# Path of the log file. Can be overridden with an environment variable
# (useful later when we run this service inside Docker).
LOG_FILE = Path(os.getenv("LOG_FILE", "logs/auth.log"))
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

# FAKE users for the lab environment only.
# A real system must never store passwords in plain text;
# they should be hashed with an algorithm like bcrypt or argon2.
DEMO_USERS = {
    "alice": "alice123",
    "bob": "bob123",
    "admin": "SuperSecret!",
}

app = FastAPI(title="ACME Corp Intranet (Lab Server)")


# ---------------------------------------------------------------
# Data model: the expected shape of the /login request body
# ---------------------------------------------------------------
class LoginRequest(BaseModel):
    username: str
    password: str


# ---------------------------------------------------------------
# Logging: write every event as a single-line JSON (JSON Lines)
# ---------------------------------------------------------------
def write_log(**fields) -> None:
    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),  # always log in UTC
        "service": "company-server",
        **fields,
    }
    line = json.dumps(event)
    print(line, flush=True)                      # print to the console
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(line + "\n")                     # append to the log file


def client_ip(request: Request) -> str:
    """Return the IP address of the client that sent the request."""
    return request.client.host if request.client else "unknown"


# ---------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------
@app.get("/health")
def health():
    """Simple health check to see if the server is up."""
    return {"status": "ok"}


@app.get("/")
def home(request: Request):
    """Simulates a normal web page request."""
    write_log(event_type="http_request", source_ip=client_ip(request), method="GET", path="/")
    return {"message": "Welcome to ACME Corp intranet"}


@app.post("/login")
def login(data: LoginRequest, request: Request):
    """Checks the credentials and logs every attempt (success or failure)."""
    success = DEMO_USERS.get(data.username) == data.password

    write_log(
        event_type="login_success" if success else "login_failed",
        source_ip=client_ip(request),
        username=data.username,
    )

    if success:
        return {"message": f"Welcome, {data.username}!"}
    # 401 = Unauthorized (standard HTTP status for failed authentication)
    return JSONResponse(status_code=401, content={"detail": "Invalid username or password"})