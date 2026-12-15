#!/usr/bin/env python3
"""Read-only fail-closed check before project commits and GitHub mutations."""
import json
import os
import subprocess
import sys

LOGIN = "levibroeksma"
USER_ID = 48326596
NAME = "Levi"
EMAIL = "48326596+levibroeksma@users.noreply.github.com"
REPOSITORY = "levibroeksma/dungeon-mastery"
REMOTE = f"https://github.com/{REPOSITORY}.git"


class Rejected(Exception):
    pass


def command(label, args):
    try:
        result = subprocess.run(args, capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        raise Rejected(label) from None
    if result.returncode:
        raise Rejected(label)
    return result.stdout.strip()


def require(condition, label):
    if not condition:
        raise Rejected(label)


def api(endpoint):
    raw = command("GitHub authentication/access", [
        "gh", "api", "--hostname", "github.com", endpoint])
    try:
        return json.loads(raw)
    except ValueError:
        raise Rejected("GitHub response format") from None


def verify():
    require(bool(os.environ.get("GH_TOKEN", "").strip()), "isolated GH_TOKEN required")
    for role in ("AUTHOR", "COMMITTER"):
        value = command("effective Git identity", ["git", "var", f"GIT_{role}_IDENT"])
        require(value.rsplit(" ", 2)[0] == f"{NAME} <{EMAIL}>", "effective Git identity")
    for key, expected in (("user.name", NAME), ("user.email", EMAIL)):
        value = command("repository-local Git identity", ["git", "config", "--local", "--get", key])
        require(value == expected, "repository-local Git identity")
    for mode in ([], ["--push"]):
        value = command("origin URL", ["git", "remote", "get-url", *mode, "--all", "origin"])
        require(value.splitlines() == [REMOTE], "origin URL")
    actor = api("user")
    require(isinstance(actor, dict) and actor.get("login") == LOGIN
            and actor.get("id") == USER_ID, "authenticated GitHub actor")
    emails = api("user/emails")
    require(isinstance(emails, list) and any(
        isinstance(entry, dict) and entry.get("email") == EMAIL
        and entry.get("verified") is True for entry in emails), "verified commit email")
    repo = api(f"repos/{REPOSITORY}")
    require(isinstance(repo, dict) and repo.get("full_name") == REPOSITORY,
            "GitHub repository")
    permissions = repo.get("permissions")
    require(isinstance(permissions, dict) and permissions.get("pull") is True
            and permissions.get("push") is True, "GitHub repository permissions")


if __name__ == "__main__":
    try:
        verify()
    except Rejected as error:
        print(f"BLOCKED: {error}. No mutation authorized.", file=sys.stderr)
        sys.exit(1)
    print("PASS: project actor, verified author/committer, origin and repository access.")
