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
                      "import json, pathlib, sys\n"
                      "d=json.loads(pathlib.Path('api.json').read_text())\n"
                      "print(json.dumps(d[sys.argv[4]]))\n")
        gh.chmod(0o755)
        self.env["PATH"] = str(self.root) + os.pathsep + self.env["PATH"]
        person = {"name": "Levi", "email": EMAIL}
        self.api = {}
        self.commit = {"sha": "a" * 40,
                       "author": {"login": "levibroeksma", "id": 48326596},
                       "committer": {"login": "levibroeksma", "id": 48326596},
                       "commit": {"author": dict(person), "committer": dict(person)}}

    def check_workflow(self, pages, accepted):
        self.api["repos/levibroeksma/dungeon-mastery/pulls/1/commits"] = pages
        (self.root / "api.json").write_text(json.dumps(self.api))
        result = subprocess.run(["bash", "-e", "-c", self.script], cwd=self.root,
                                env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, accepted, result.stdout + result.stderr)

    def test_correct_actor_and_commit_accounts_are_accepted(self):
        self.check_workflow([[self.commit]], True)

    def github_update(self):
        update = json.loads(json.dumps(self.commit))
        update["sha"] = "b" * 40
        update["committer"] = {"login": "web-flow", "id": 19864447}
        update["commit"]["committer"] = {"name": "GitHub", "email": "noreply@github.com"}
        update["commit"]["verification"] = {
            "verified": True, "reason": "valid", "signature": "fixture-signature",
            "payload": "fixture-payload"}
        update["parents"] = [{"sha": self.commit["sha"]}, {"sha": "c" * 40}]
        prefix = "repos/levibroeksma/dungeon-mastery/"
        self.api[prefix + "commits/" + update["sha"]] = update
        self.api[prefix + "pulls/1"] = {
            "number": 1, "user": {"login": "levibroeksma", "id": 48326596},
            "head": {"sha": update["sha"], "repo": {"full_name": "levibroeksma/dungeon-mastery"}},
            "base": {"ref": "main", "sha": "d" * 40,
                     "repo": {"full_name": "levibroeksma/dungeon-mastery"}}}
        self.api[prefix + "git/ref/heads/main"] = {"object": {"sha": "c" * 40}}
        self.api[prefix + "compare/" + "c" * 40 + "..." + "c" * 40] = {
            "status": "identical", "behind_by": 0, "merge_base_commit": {"sha": "c" * 40}}
        return update

    def test_verified_github_base_update_is_accepted_using_live_base_ref(self):
        update = self.github_update()
        self.check_workflow([[self.commit, update]], True)

    def test_signed_base_update_from_earlier_base_history_is_accepted(self):
        update = self.github_update()
        update["parents"][1]["sha"] = "e" * 40
        self.api["repos/levibroeksma/dungeon-mastery/compare/" + "e" * 40 + "..." + "c" * 40] = {
            "status": "ahead", "behind_by": 0, "merge_base_commit": {"sha": "e" * 40}}
        self.check_workflow([[self.commit, update]], True)

    def test_multiple_signed_base_updates_across_pages_are_accepted(self):
        first = self.github_update()
        first["parents"][1]["sha"] = "e" * 40
        self.api["repos/levibroeksma/dungeon-mastery/compare/" + "e" * 40 + "..." + "c" * 40] = {
            "status": "ahead", "behind_by": 0, "merge_base_commit": {"sha": "e" * 40}}
        second = json.loads(json.dumps(first))
        second["sha"] = "f" * 40
        second["parents"] = [{"sha": first["sha"]}, {"sha": "c" * 40}]
        self.api["repos/levibroeksma/dungeon-mastery/commits/" + second["sha"]] = second
        self.api["repos/levibroeksma/dungeon-mastery/pulls/1"]["head"]["sha"] = second["sha"]
        self.check_workflow([[self.commit, first], [second]], True)

    def test_missing_or_unverified_github_signature_is_blocked(self):
        for field, value in (("verified", False), ("verified", "true"),
                             ("reason", "invalid"), ("signature", ""), ("payload", None)):
            with self.subTest(field=field, value=value):
                update = self.github_update()
                update["commit"]["verification"][field] = value
                self.check_workflow([[self.commit, update]], False)
        update = self.github_update()
        del update["commit"]["verification"]
        self.check_workflow([[self.commit, update]], False)

    def test_signed_update_cannot_bypass_author_or_workflow_actor(self):
        for field, value in (("login", "another-user"), ("id", 12)):
            with self.subTest(field=field):
                update = self.github_update()
                update["author"][field] = value
                self.check_workflow([[self.commit, update]], False)
        update = self.github_update()
        self.env["GITHUB_ACTOR"] = "another-user"
        self.check_workflow([[self.commit, update]], False)

    def test_signed_update_requires_exact_github_committer(self):
        for section, field, value in (("committer", "login", "another-bot"),
                                      ("committer", "id", 12),
                                      ("git", "name", "Other"),
                                      ("git", "email", "other@example.invalid")):
            with self.subTest(section=section, field=field):
                update = self.github_update()
                target = update["commit"]["committer"] if section == "git" else update["committer"]
                target[field] = value
                self.check_workflow([[self.commit, update]], False)

    def test_signed_single_parent_or_unrelated_merge_is_blocked(self):
        variants = ([{"sha": "a" * 40}],
                    [{"sha": "a" * 40}, {"sha": "c" * 40}, {"sha": "e" * 40}],
                    [{"sha": "e" * 40}, {"sha": "c" * 40}],
                    [{"sha": "b" * 40}, {"sha": "c" * 40}],
                    [{"sha": "a" * 40}, {"sha": "a" * 40}])
        for parents in variants:
            with self.subTest(parents=parents):
                update = self.github_update()
                update["parents"] = parents
                self.check_workflow([[self.commit, update]], False)

    def test_signed_update_requires_base_ancestry_not_just_signature(self):
        key = "repos/levibroeksma/dungeon-mastery/compare/" + "c" * 40 + "..." + "c" * 40
        for field, value in (("status", "diverged"), ("behind_by", 1),
                             ("merge_base_commit", {"sha": "e" * 40})):
            with self.subTest(field=field):
                update = self.github_update()
                self.api[key][field] = value
                self.check_workflow([[self.commit, update]], False)

    def test_signed_update_requires_owner_same_repo_and_persistent_base(self):
        key = "repos/levibroeksma/dungeon-mastery/pulls/1"
        for scenario in ("fork", "other-target-repo", "other-base", "other-owner", "wrong-head"):
            with self.subTest(scenario=scenario):
                update = self.github_update()
                pr = self.api[key]
                if scenario == "fork": pr["head"]["repo"]["full_name"] = "another/fork"
                elif scenario == "other-target-repo": pr["base"]["repo"]["full_name"] = "another/repo"
                elif scenario == "other-base": pr["base"]["ref"] = "feature/temporary"
                elif scenario == "other-owner": pr["user"]["login"] = "another-user"
                else: pr["head"]["sha"] = "e" * 40
                self.check_workflow([[self.commit, update]], False)

    def test_unavailable_or_mismatched_commit_proof_is_blocked(self):
        key = "repos/levibroeksma/dungeon-mastery/commits/" + "b" * 40
        update = self.github_update()
        del self.api[key]
        self.check_workflow([[self.commit, update]], False)
        update = self.github_update()
        self.api[key] = json.loads(json.dumps(update))
        self.api[key]["sha"] = "e" * 40
        self.check_workflow([[self.commit, update]], False)

    def test_malformed_live_base_ref_is_blocked(self):
        update = self.github_update()
        self.api["repos/levibroeksma/dungeon-mastery/git/ref/heads/main"] = {"object": {"sha": "invalid"}}
        self.check_workflow([[self.commit, update]], False)

    def test_wrong_actor_is_blocked(self):
        self.env["GITHUB_ACTOR"] = "another-user"
        self.check_workflow([[self.commit]], False)

    def test_wrong_committer_on_later_page_is_blocked(self):
        wrong = json.loads(json.dumps(self.commit))
        wrong["sha"] = "e" * 40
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
