# Project identity checks

Use the isolated Cloud-provided `GH_TOKEN`, or an equivalent isolated project
credential locally. Do not copy it into a file, command, Git config or log.
No shared `gh auth switch` is needed on this path. The default desktop account
stays untouched on success, failure and cancellation.

In this checkout, configure local identity and hooks once:

```sh
git config --local user.name Levi
git config --local user.email 48326596+levibroeksma@users.noreply.github.com
git config --local user.useConfigOnly true
git config --local core.hooksPath tooling/hooks
python3 -m unittest discover -s tooling/tests -v
python3 tooling/verify-identity.py
```

Before each commit, push or GitHub mutation, run the verifier and stop unless it
succeeds. Select the connection whose authenticated account is `levibroeksma`.
When using the GitHub connector, verify that connection independently too; a
shell credential check does not authenticate a connector connection.
The hooks repeat the check for ordinary Git commits and pushes. They do not
replace CI or human review and cannot prevent a deliberate hook bypass.
Do not use `--no-verify` or another account to get around a failed check.

The read-only `Project identity` PR workflow runs without checking out or
executing PR code, installing dependencies, deploying or creating databases.
It uses the runner's existing Python and GitHub CLI. A read-only Actions token
does not identify the human sender; the workflow separately validates
`github.actor` and GitHub's commit account associations.
Ordinary committers retain the exact project identity requirement. The proposed
[ADR 0004 correction](../docs/adr/0004-verified-github-base-integrations.md) adds
read-only signature and base-parent proof for owner-authored GitHub integrations;
it does not change this local verifier or authorize another project login.

The API endpoint `/user/emails` must be available to the isolated project
credential. If verification fails or the token expires, stop. Do not broaden
credentials automatically. See [the specification](../docs/specifications/e01-m01-07.md)
for acceptance limits, especially least privilege and branch protection.

Before opening a PR, verify its persistent base and prerequisite merge under
[ADR 0001](../docs/adr/0001-persistent-pr-bases.md). Never target a temporary work
branch. GitHub deletes merged work heads automatically once the owner enables
that setting; `main`/`develop` persist. Identity checks do not prove that branch
protection or automatic deletion is configured.
