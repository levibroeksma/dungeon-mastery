"""Exercise the identity CLI through Git and a synthetic GitHub API process."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import unittest

CHECK = Path(__file__).resolve().parents[1] / "verify-identity.py"
EMAIL = "48326596+levibroeksma@users.noreply.github.com"
REPO = "https://github.com/levibroeksma/dungeon-mastery.git"


class IdentityCLI(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.env = {k: v for k, v in os.environ.items()
                    if not k.startswith(("GIT_", "GH_", "GITHUB_"))}
        self.env.update(HOME=str(self.root), GIT_CONFIG_NOSYSTEM="1",
                        GH_TOKEN="synthetic-credential-do-not-log")
        self.git("init", "--quiet")
        self.git("config", "user.name", "Levi")
        self.git("config", "user.email", EMAIL)
        self.git("remote", "add", "origin", REPO)
        self.fixture = {
            "user": {"login": "levibroeksma", "id": 48326596},
            "user/emails": [{"email": EMAIL, "verified": True}],
            "repos/levibroeksma/dungeon-mastery": {
                "full_name": "levibroeksma/dungeon-mastery",
                "permissions": {"pull": True, "push": True}},
        }
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        gh = bin_dir / "gh"
        gh.write_text("#!" + sys.executable + "\n"
                      "import json, pathlib, sys\n"
                      "if sys.argv[1:4] != ['api', '--hostname', 'github.com']:\n"
                      "    raise SystemExit(90)\n"
                      "d=json.loads(pathlib.Path('api.json').read_text())\n"
                      "if 'error' in d:\n"
                      "    print('synthetic-credential-do-not-log', file=sys.stderr)\n"
                      "    raise SystemExit(1)\n"
                      "print(json.dumps(d[sys.argv[4]]))\n")
        gh.chmod(0o755)
        self.env["PATH"] = str(bin_dir) + os.pathsep + self.env["PATH"]

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, env=self.env,
                              capture_output=True, text=True, check=True)

    def check_cli(self, accepted):
        (self.root / "api.json").write_text(json.dumps(self.fixture))
        before = (self.root / ".git/config").read_bytes()
        result = subprocess.run([sys.executable, str(CHECK)], cwd=self.root,
                                env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, accepted, result.stdout + result.stderr)
        self.assertNotIn("synthetic-credential-do-not-log", result.stdout + result.stderr)
        self.assertEqual(before, (self.root / ".git/config").read_bytes())
        self.assertFalse((self.root / ".gitconfig").exists())

    def test_verified_project_identity_is_accepted_without_account_switch(self):
        self.check_cli(True)

    def test_missing_credential_does_not_fall_back_to_saved_cli_account(self):
        del self.env["GH_TOKEN"]
        self.check_cli(False)

    def test_wrong_github_actor_is_blocked(self):
        self.fixture["user"] = {"login": "another-user", "id": 12}
        self.check_cli(False)

    def test_spoofed_login_with_wrong_account_id_is_blocked(self):
        self.fixture["user"]["id"] = 12
        self.check_cli(False)

    def test_unverified_commit_email_is_blocked(self):
        self.fixture["user/emails"][0]["verified"] = False
        self.check_cli(False)

    def test_missing_push_permission_is_blocked(self):
        self.fixture["repos/levibroeksma/dungeon-mastery"]["permissions"]["push"] = False
        self.check_cli(False)

    def test_wrong_author_or_committer_override_is_blocked(self):
        for role in ("AUTHOR", "COMMITTER"):
            with self.subTest(role=role):
                self.env[f"GIT_{role}_EMAIL"] = "other@example.invalid"
                self.check_cli(False)
                del self.env[f"GIT_{role}_EMAIL"]

    def test_wrong_local_identity_is_blocked_even_when_environment_masks_it(self):
        self.git("config", "user.name", "Other")
        self.env.update(GIT_AUTHOR_NAME="Levi", GIT_COMMITTER_NAME="Levi")
        self.check_cli(False)

    def test_wrong_push_url_or_extra_url_is_blocked(self):
        for url in ("https://github.com/another/repo.git", REPO):
            with self.subTest(url=url):
                self.git("config", "--add", "remote.origin.pushurl", url)
                if url == REPO:
                    self.git("config", "--add", "remote.origin.pushurl", url)
                self.check_cli(False)
                self.git("config", "--unset-all", "remote.origin.pushurl")

    def test_effective_git_url_rewrite_is_blocked(self):
        self.git("config", "url.https://github.com/another/repo.git.insteadOf", REPO)
        self.check_cli(False)

    def test_api_failure_is_blocked_without_leaking_credentials(self):
        self.fixture = {"error": True}
        self.check_cli(False)

    def test_malformed_api_shapes_are_blocked(self):
        for endpoint in self.fixture:
            original = self.fixture[endpoint]
            with self.subTest(endpoint=endpoint):
                self.fixture[endpoint] = None
                self.check_cli(False)
                self.fixture[endpoint] = original

    def test_pre_push_hook_blocks_an_explicit_unapproved_destination(self):
        result = subprocess.run(["sh", str(CHECK.parent / "hooks/pre-push"),
                                 "another", "https://github.com/another/repo.git"],
                                cwd=self.root, env=self.env, capture_output=True)
        self.assertNotEqual(result.returncode, 0)


class WorkflowIdentityCLI(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        workflow = CHECK.parent.parent / ".github/workflows/identity.yml"
        self.script = textwrap.dedent(workflow.read_text().split("        run: |\n", 1)[1])
        self.env = {k: v for k, v in os.environ.items()
                    if not k.startswith(("GH_", "GITHUB_"))}
        self.env.update(GITHUB_ACTOR="levibroeksma",
                        GITHUB_REPOSITORY="levibroeksma/dungeon-mastery", PR_NUMBER="1")
        gh = self.root / "gh"
        gh.write_text("#!" + sys.executable + "\n"
                      "import pathlib\nprint(pathlib.Path('pages.json').read_text())\n")
        gh.chmod(0o755)
        self.env["PATH"] = str(self.root) + os.pathsep + self.env["PATH"]
        person = {"name": "Levi", "email": EMAIL}
        self.commit = {"author": {"login": "levibroeksma", "id": 48326596},
                       "committer": {"login": "levibroeksma", "id": 48326596},
                       "commit": {"author": dict(person), "committer": dict(person)}}

    def check_workflow(self, pages, accepted):
        (self.root / "pages.json").write_text(json.dumps(pages))
        result = subprocess.run(["bash", "-e", "-c", self.script], cwd=self.root,
                                env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, accepted, result.stdout + result.stderr)

    def test_correct_actor_and_commit_accounts_are_accepted(self):
        self.check_workflow([[self.commit]], True)

    def test_wrong_actor_is_blocked(self):
        self.env["GITHUB_ACTOR"] = "another-user"
        self.check_workflow([[self.commit]], False)

    def test_wrong_committer_on_later_page_is_blocked(self):
        wrong = json.loads(json.dumps(self.commit))
        wrong["commit"]["committer"]["email"] = "other@example.invalid"
        self.check_workflow([[self.commit], [wrong]], False)

    def test_unassociated_git_metadata_is_blocked(self):
        self.commit["author"] = None
        self.check_workflow([[self.commit]], False)

    def test_missing_and_malformed_commit_metadata_is_blocked(self):
        for pages in ([], [[]], None, [[{}]], {"message": "denied"}):
            with self.subTest(pages=pages):
                self.check_workflow(pages, False)


if __name__ == "__main__":
    unittest.main()
