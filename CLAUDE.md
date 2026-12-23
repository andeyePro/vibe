# vibe

A single-command, containerised coding environment for Claude Code (product name: Vibe&I). `cd project && vibe` launches an isolated Docker container with Claude Code pre-authenticated against the user's Claude Pro/Max subscription, a per-repo fine-grained GitHub PAT, and outbound SSH to remote dev machines.

## Onboarding

If a user pointed you at this file and asked you to take them through vibe onboarding (they may not be a coder): read [`ONBOARDING.md`](https://github.com/andeyePro/vibe/blob/main/ONBOARDING.md) in this repo and follow it. It is written for you, the assisting Claude – it walks a non-coder from an empty Mac to their first vibe session, one verified step at a time. Everything below this section is for Claudes working on vibe's own source.

## Project context

- Script: `./vibe` (bash) — the entrypoint users invoke as `vibe`.
- Container: Anthropic's official Claude Code devcontainer, vendored under `devcontainer/` with vibe-specific patches (openssh-client, shellcheck, credential helper, firewall tweaks, mDNS, env hint, PreToolUse/Stop hooks, curated agents/commands sync).
- Language profiles: `devcontainer/profiles/<name>/Dockerfile` — thin child images built `FROM` the base `vibe-dev:latest` (`python` shipped; `--profile <name>`, `.vibe/profile`, or `VIBE_PROFILE` select one). Toolchain only, never project deps; see README's "Language profiles" section.
- Shipped extras: `devcontainer/commands/` (/budget, /c, /diet, /feast, /learn, /repo, /review, /ask, /sp, /vs, /vss, /vsss, /wide, /narrow), `devcontainer/agents/` (code-reviewer, code-writer, security-review, shellcheck-fixer, software-architect), `devcontainer/hooks/` (check-numbering.sh, copy-last-block.sh — both opt-in via `~/.claude/settings.json`), and `devcontainer/claude-md/` fragments (web-research, ssh-discipline, learnings, auto-memory-scope, content-guard, vibe-cli, workspace-is-the-repo, …). All synced into the persistent `~/.claude/` volume by `install-claude-extras.sh` on every container start; user-authored files in the same dirs are left alone.
- Target users: macOS primary (tested on Darwin), Linux secondary. Uses OrbStack or Docker Desktop.
- Auth model: Claude Pro/Max subscription (never API key); GitHub fine-grained PAT per repo (blast-radius argument — each container can only touch one repo).
- Repo home: `github.com/andeyePro/vibe` (transferred from Aqueum 2026-07-08); site source in `site/` (Astro one-pager) deploys to vibe.andeye.com via Cloudflare Pages.
- Public-facing docs: `README.md`, `ONBOARDING.md` (agent-led non-coder onboarding), `CONTRIBUTING.md` (how to contribute), `CONTRIBUTORS.md` (who has — the ledger andeye's revenue-share promise operates on), `SECURITY.md`, `RELEASING.md` + `VERSION` (semver, `vibe --version`). Keep these consistent when features change.

## Testing

- `python3 code-check.py` — shellcheck over `vibe` + all `.sh` files. Fast. Run on every change. Add `--json` for machine-readable output (single JSON object on stdout: `tool`, `shellcheck_version`, `files_checked`, `findings`, `summary`).
- `python3 smoke-test.py` — host-side black-box tests (no docker, no network). Covers `--help`, write-env-hint block management, token helpers, and 480+ more `test_*` functions; a full run takes several minutes. `smoke-test.py` is a thin entrypoint over the `smoke/` package: `smoke/_core.py` (shared imports/constants/helpers/`FAILURES`), `smoke/checks_NN_<theme>.py` (~11 files, each ≤1,500 lines, grouped by theme), `smoke/runner.py` (`main()`). Add new tests to the thematic `checks_NN` part they belong with — keep every part ≤1,500 lines, split into a new part before crossing that line.
- `cd site && npm run check` — builds the vibe.andeye.com page and runs `site-check.mjs` post-build assertions (CTA hrefs, journey deck integrity, copy-accuracy guards, no raw emails). Run on any `site/` change.
- `MANUAL-TESTS.md` — end-to-end checklist for container lifecycle behaviour (auto-rebuild, partial-fail retry, SSH, bind mounts). Run before shipping changes that touch the Dockerfile, devcontainer.json, postStartCommand, or the vibe launcher.
- Review-size policy and the hot files that always get `/code-review high` before merge: `docs/review-focus.md`.
- **Never add a `docker volume rm`, a `--volumes` prune, or a `docker rm -v` to the launcher.** `vibe-claude-config` holds the Claude Pro/Max login; `vibe-bash-history` holds shell history. Losing them to a Docker reset once (2026-09-17) was enough. `smoke/checks_34_docker_hygiene.py` lints the whole launcher for this, and asserts it against the docker call log of every `vibe clean` mode — if you need a new reclaim path, it goes through `vibe clean` and it stays volume-free.
- A spawned child never inherits this process's real stdin: `smoke/_core.py`'s `run()`/`run_bytes()` pass `stdin=subprocess.DEVNULL` whenever no `input`/`input_bytes` is given, and every direct `subprocess.run`/`Popen`/`check_output`/`call` in `smoke/*.py` does the same by hand where it doesn't route through those wrappers — a background/CI run with no controlling TTY leaves stdin open-but-never-written, and a child that reads from it hangs forever instead of failing fast (task_035, triggered by a 55-minute hang inside a `vibe learn` test). Run `python3 smoke-test.py < /dev/null` for any background/detached invocation, so a hang is impossible even if a new call site forgets this rule.
- Every test that sources `install-claude-extras.sh`, runs a `vibe learn` argv, or sources `init-firewall.sh` builds its subprocess `env` through `smoke/_core.py`'s `_isolate_extras_env` (or `_fw_run`, which itself calls the builder) — never an inline `{**os.environ, ...}` literal. The builder sandboxes HOME/CLAUDE_CONFIG_DIR/GIT_CONFIG_GLOBAL/GH_META_CACHE so a fixture run can never read or write the real `~/.claude` state or `~/.claude/vibe-firewall/gh-meta-cache.json`; overriding a key afterward (e.g. to the test's own fixture path) is fine, an env built without the call is not.
- No permanent test pins a fixed commit sha as its baseline — the tree at a given sha drifts the moment a later commit touches the pinned path (task_028/029 broke this way). A `git show <sha>:`/`git diff <sha>` literal in `smoke/*.py` must be registered in `HISTORICAL_PINS_ALLOWED` (`smoke/_core.py`) with a one-line reason; `HEAD` and shas a test generates at runtime against its own throwaway repo don't need an entry.

## The review pile is pull, not push — fromClaude is the push channel

`TODO.md` opens with a `## For Martin (review and decide)` section. `/brain2/andeye/vibe-fromClaude.md` is the channel Martin actually reads.

**Do NOT list the pile unprompted.** Not at session start, not appended to an unrelated answer. Martin asked for this explicitly (2026-09-07): re-reading the same backlog every time he asks something unrelated spends output tokens he didn't ask for. Surface it only when he asks — "what's outstanding", "what needs me", "walk me through the pile", or a `/vss`-style request to pick work off it.

**Everything you need Martin to do or respond to goes in `vibe-fromClaude.md`** — his correction, 2026-09-07, overriding an earlier split that kept hands-on tasks out of it. That includes:

- decisions and questions (approve a spec, pick an option, answer a design call), AND
- hands-on tasks — run a manual test and report what you see, launch something and check it looks right, paste a file, push a batch, create a key.

If it needs his hands or his judgement, it is an item in that file. The only things that stay TODO-only are work Claude can do without him.

Format: one contiguous ordered list, per `/brain2/meta/fromto-format.md` — plain English, one action point per item, no internal jargon (restate what each thing is; see the auto-memory on this). Append new items rather than renumbering, so answers-by-number can't go stale. `TODO.md` remains the full backlog with the detail; fromClaude is the short actionable face of it.

Tick items off (`[ ]` → `[x]`) only when Martin confirms an action complete OR when an autonomous run from `## Small bounded items I can ship without further input` lands a closing commit. Don't tick on assumption.

## TODO.md and CHANGELOG.md

**`TODO.md`, `.vs/` and `.vss/` are private to the maintainer's checkout (Martin, 2026-12-23).** They are gitignored and untracked: keep using them on disk, never `git add -f` them. Where a harness command says to commit or `git mv` a file under `.vs/` or `.vss/`, just write or `mv` it. In a public clone they don't exist, so no test may require them. `CHANGELOG.md` is the public record; write it as something a stranger will read.

Two canonical files. Different audiences, different lifecycles. **Don't put done items in TODO.md.**

`TODO.md` — open backlog plus parked/abandoned items. Maintainer-facing.

- **Plan step:** when the user approves a plan or you break work into discrete tasks, append them under `## Open` in `TODO.md` with a one-line description. Markers: `[ ]` open · `[!]` failed/abandoned.
- **Abandoned items stay in `## Open` with `[!]`** plus a one-line note on what was tried and why it didn't work — that failure memory is the point. They are NOT moved to CHANGELOG.
- TODO.md is for persistent, cross-session work tracking — distinct from in-session `TaskCreate` todos, which are ephemeral scratchpad.

`CHANGELOG.md` — done-work audit log. Reader-facing (a future maintainer or upstream PR reviewer can scan it without slogging through Open backlog).

- **Review step:** when closing a successful task, append a `[x] **<title>** — <narrative>` entry to `CHANGELOG.md` (NOT to `TODO.md ## Done` — that section no longer exists). Reverse-chronological: newest at top, under the most recent date heading.
- Date headings (`## YYYY-MM-DD`) group same-day commits. New day → new heading.
- Keep entries bullet-sized but include enough context for a future PR reviewer to understand what shipped (commit SHA, what changed, why).
- Commit CHANGELOG updates in the SAME commit as the code change that closed the task — history stays paired.

Convention reasoning: this split was adopted 2026-05-08 after an upstream maintainer (gniezen on amy-bo/electroPioreactor PR #16) couldn't tell whether a TODO file was a TODO or a CHANGELOG. Mixed-purpose TODO confuses external reviewers and dilutes both signals. Two files, one job each.

## Invariants (don't break these)

- `vibe` must work from any project folder with a single command, no arguments needed.
- GitHub credentials never leave the user's machine unencrypted beyond `~/.vibe/tokens` (chmod 600).
- Claude Code must use subscription auth (`forceLoginMethod: "claudeai"`), never fall back to `ANTHROPIC_API_KEY`.
- The container must run with `--permission-mode bypassPermissions` safely — firewall in `init-firewall.sh` is the network backstop, hooks in `guard-bash.sh` + `settings.local.json` are the tool-call backstop. Don't weaken either.
- Every fine-grained PAT stays scoped to **one repo**. A container's blast radius is exactly the repos announced in its launch header — the project repo plus any declared shared repos (`/repos/*`) — each served by its own single-repo token, routed by `credential.useHttpPath` in `devcontainer/credential-helper.sh`. Never a multi-repo token; never one token reused across repos. Don't suggest workflows that need broader scopes.

## Non-goals and boundaries

- **Nothing that spends beyond the user's Pro/Max subscription by default.** Credit-billed features are allowed only off-by-default behind explicit per-launch consent — `vibe --fable` is the shipped pattern (quotes the rates, defaults to No, `VIBE_FABLE_CREDITS_OK=1` is the standing opt-in), and the `/vs` escalation ladder asks before any credit-billed rung. Features that need an API key with no consent gate stay out of core.
- **Windows support is unmaintained, not unwelcome.** The maintainer has no Windows machine to test on; WSL2 + Docker already works. A contributor who wants to build and own native Windows support is welcome, provided it doesn't complicate the macOS/Linux path.

(Older scoping notes listed remote-host containers and parallel-session management as non-goals; removed 2026-07-08 — they were early claudebox-era decisions, and contributions there are fair game if they keep the invariants above.)
