# Security

Vibe&I (the command is still `vibe`) runs Claude Code in a `--permission-mode bypassPermissions` container. Two backstops limit what that agent can do: a fail-closed network firewall (`devcontainer/init-firewall.sh` — egress DROP by default, allowlist for GitHub/npm/Anthropic/VS Code plus outbound SSH) and PreToolUse tool-call hooks (`devcontainer/guard-bash.sh`, `devcontainer/guard-fs.sh`). Credentials are scoped tightly rather than kept out of the container: the GitHub token is a per-repo fine-grained PAT that the container can read (blast radius is one repo; keeping it on the host is a proposal in `docs/alternatives.md`), auth is the user's Claude Pro/Max subscription and never an API key, and secrets never leave the machine unencrypted beyond `~/.vibe/tokens` (chmod 600).

The two are not equally strong. The running firewall can't be changed from the session; the hooks catch mistakes, and an agent set on getting round them can. Your `~/.ssh` is also copied into the container, and its keys are not limited to one repo. [`docs/guarantees.md`](docs/guarantees.md) lists what is proved, what rests on GitHub or Docker, and what is not guaranteed.

A security issue in vibe is anything that breaks one of those backstops beyond the limits listed there.

One data-location note: per-project session history and auto-memory live on the host at `~/.vibe/projects/<sha1-of-project-path>/` (chmod 700, like `~/.vibe/tokens`), not in a Docker volume. Session transcripts can quote secret material seen in-session, so that tree is included in whatever host-side backup/sync/indexing covers your home directory — treat it accordingly.

One fail-closed fallback note: if the live fetch of GitHub's published IP ranges fails at container start, `init-firewall.sh` boots on the last good copy instead of failing closed outright, but only from a narrowly-trusted cache — a root-owned 0700 directory inside the persistent volume, holding a 0600 uid-owned non-symlink file younger than 7 days, re-validated on read (`.web`/`.api`/`.git` shape, every IPv4 range public with a /16 floor) so an unprivileged in-container process can't plant firewall input. The PAT used for the authenticated fetch (5,000/h vs. the shared 60/h anonymous limit) is read from stdin only, never argv or env. No live fetch and no valid cache still fails closed.

## In scope

- Firewall bypass — reaching a non-allowlisted host from inside the container, or a change that leaves egress open on error instead of failing closed.
- Changing the running firewall from inside a session.
- Hook bypass — getting a Write/Edit/MultiEdit or a shell-write idiom past `guard-fs.sh`/`guard-bash.sh` (path traversal, split writes, interpreter-embedded writes) when it should have prompted.
- Credential leakage — a PAT, subscription token, or SSH key escaping the container, landing in the repo, or being written anywhere beyond `~/.vibe/tokens`.
- PAT scope escalation — a workflow that needs, grants, or exploits GitHub access broader than the single target repo.
- Anything that lets the container mutate the host outside the intended bind mounts.

## Out of scope

- Bugs in Claude Code itself, Docker Desktop, OrbStack, or the base devcontainer image. Report those to their own projects upstream.
- The container being able to run arbitrary code or reach allowlisted hosts. That is the design, not a vulnerability.
- Outbound SSH to hosts the user already has keys for. That is a deliberate capability.

## How to report

Use this repository's Security tab, "Report a vulnerability" (GitHub private vulnerability reporting). That keeps the report private until there's a fix.

If private reporting is unavailable, contact the maintainer via https://github.com/Aqueum and we'll open a private channel from there.

Please don't open a public issue for a vulnerability.

vibe is maintained by one person. There's no response-time guarantee — reports are read and acted on as fast as is realistic, not on an SLA.
