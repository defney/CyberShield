"""
Lab client that generates traffic against the company-server.

Roles:
  normal   -> Client 1: a regular employee who logs in from time to time
  web      -> Client 2: browses the intranet with normal web requests
  attacker -> Client 3: runs brute-force login attempts (LAB USE ONLY!)
"""

import argparse
import os
import random
import time
from urllib.parse import urlparse

import requests

# ---------------------------------------------------------------
# Safety guard: this client may ONLY target our own lab server.
# ---------------------------------------------------------------
ALLOWED_HOSTS = {"127.0.0.1", "localhost", "company-server"}

# A short list of common weak passwords used by the attacker.
# The real admin password is placed at the end on purpose:
# many failures followed by a success is a classic sign of a compromised account.
WORDLIST = [
    "123456", "password", "admin", "admin123", "qwerty",
    "letmein", "welcome", "Passw0rd", "root", "changeme",
    "SuperSecret!",
]


def check_target(server_url: str) -> None:
    """Stop the program if the target is not an allowed lab host."""
    host = urlparse(server_url).hostname
    if host not in ALLOWED_HOSTS:
        raise SystemExit(
            f"Refusing to run: '{host}' is not an allowed lab host {sorted(ALLOWED_HOSTS)}"
        )


def wait_for_server(server_url: str) -> None:
    """Wait until the server answers /health (useful when containers start together)."""
    while True:
        try:
            requests.get(f"{server_url}/health", timeout=2)
            return
        except requests.exceptions.ConnectionError:
            print("Server is not reachable yet, retrying in 2 seconds...")
            time.sleep(2)


def login(server_url: str, username: str, password: str) -> bool:
    """Send a login request. Returns True if the login was successful."""
    response = requests.post(
        f"{server_url}/login",
        json={"username": username, "password": password},
        timeout=5,
    )
    return response.status_code == 200


# ---------------------------------------------------------------
# Roles
# ---------------------------------------------------------------
def run_normal(server_url: str) -> None:
    """Client 1: a normal user who logs in every 5-15 seconds."""
    while True:
        # 10% chance of a typo, because real users make mistakes too
        password = "alice123" if random.random() > 0.1 else "alice12"
        ok = login(server_url, "alice", password)
        print(f"[normal] alice login -> {'success' if ok else 'FAILED (typo)'}")
        time.sleep(random.uniform(5, 15))


def run_web(server_url: str) -> None:
    """Client 2: browses pages every 1-5 seconds."""
    pages = ["/", "/", "/", "/health"]  # "/" appears more often on purpose
    while True:
        path = random.choice(pages)
        response = requests.get(f"{server_url}{path}", timeout=5)
        print(f"[web] GET {path} -> {response.status_code}")
        time.sleep(random.uniform(1, 5))


def run_attacker(server_url: str) -> None:
    """Client 3: tries many passwords for 'admin' very quickly."""
    while True:
        print("[attacker] starting brute-force wave against 'admin'")
        for password in WORDLIST:
            if login(server_url, "admin", password):
                print(f"[attacker] PASSWORD FOUND: {password}")
                break
            print(f"[attacker] failed: {password}")
            time.sleep(random.uniform(0.1, 0.3))  # much faster than a human
        print("[attacker] wave finished, waiting 60 seconds...")
        time.sleep(60)


ROLES = {
    "normal": run_normal,
    "web": run_web,
    "attacker": run_attacker,
}


def main() -> None:
    parser = argparse.ArgumentParser(description="CyberShield lab client")
    # Command-line arguments win; otherwise fall back to environment variables (for Docker)
    parser.add_argument("--role", choices=list(ROLES), default=os.getenv("CLIENT_ROLE", "normal"))
    parser.add_argument("--server", default=os.getenv("SERVER_URL", "http://127.0.0.1:8000"))
    args = parser.parse_args()

    check_target(args.server)
    print(f"Starting client with role '{args.role}' -> {args.server}")
    wait_for_server(args.server)

    try:
        ROLES[args.role](args.server)
    except KeyboardInterrupt:
        print("\nClient stopped.")


if __name__ == "__main__":
    main()