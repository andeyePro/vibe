# vibe Integration Test Checklist

Use this checklist to test vibe's full end-to-end functionality including container lifecycle. Complete the prerequisites first, then work through each test case.

## Prerequisites

Before running integration tests, ensure:

- [ ] `docker` is installed (OrbStack on macOS or Docker Desktop)
- [ ] `devcontainer` CLI is installed: `npm install -g @devcontainers/cli`
- [ ] `gh` CLI is installed and authenticated: `gh auth login`
- [ ] Run the vibe installer:
  ```bash
  bash <(curl -fsSL https://raw.githubusercontent.com/andeyePro/vibe/main/install.sh)
  ```
- [ ] Verify installation: `which vibe` (should be in ~/bin or on PATH)
- [ ] Create a test project: `mkdir -p ~/Projects/vibe-test && cd ~/Projects/vibe-test`

---

## Test Cases

### Test 1: Basic Launch from Project Directory
```bash
cd ~/Projects/vibe-test
vibe
```

**Expected:**
- [ ] Displays: "🚀 vibe session starting"
- [ ] Project path shown correctly
- [ ] Banner includes `hooks : tool-call guards + idle bell`
- [ ] Banner includes `extras  : 14 commands (/vs /vss /vsss /wide /learn /budget …) · 5 agents`
- [ ] Container builds (first run only)
- [ ] Claude Code launches in the container
- [ ] Can interact with Claude Code

**If Git Repo Not Found:**
- [ ] Prompted: "Create a GitHub repo for it?"
- [ ] Can enter repo name or skip
- [ ] If skipped, still launches without GitHub

**If Token Needed:**
- [ ] Browser opens to GitHub fine-grained token creation page
- [ ] Can paste token
- [ ] Token saved to ~/.vibe/tokens (chmod 600)

---

### Test 2: Launch with Project Name
```bash
vibe vibe-test
```

**Expected:**
- [ ] Resolves to ~/Projects/vibe-test
- [ ] Skips GitHub setup (token already saved from Test 1)
- [ ] Container starts
- [ ] Claude Code launches

---

### Test 3: Multiple Projects
```bash
mkdir -p ~/Projects/project-a ~/Projects/project-b
cd ~/Projects/project-a && git init
cd ~/Projects/project-b && git init

vibe --list
```

**Expected:**
- [ ] Lists both projects
- [ ] Each has own token (or "never ask" skip)

---

### Test 4: Rebuild Container
```bash
vibe --rebuild
```

**Expected:**
- [ ] Removes old container
- [ ] Rebuilds image from devcontainer.json
- [ ] Launches fresh container
- [ ] Claude Code starts

---

### Test 5: GitHub Integration
```bash
cd ~/Projects/vibe-test
# If repo exists:
git remote add origin https://github.com/YOUR_USERNAME/vibe-test.git
```

**Expected:**
- [ ] vibe detects the GitHub remote
- [ ] Prompts for token setup
- [ ] Token saved for that specific repo
- [ ] Token file shows: `github.com/YOUR_USERNAME/vibe-test=ghp_...`

---

### Test 6: Settings File Verification
```bash
# Inside the container (after vibe launches):
cat .claude/settings.local.json
git status
```

**Expected:**
- [ ] `.claude/settings.local.json` exists and contains:
  - `permissions.defaultMode: "bypassPermissions"`
  - `forceLoginMethod: "claudeai"`
  - `hooks.PreToolUse` matcher `Bash` → `/usr/local/bin/guard-bash.sh`
  - `hooks.Stop` and `hooks.Notification` each → `printf '\a' >&2`
- [ ] File not shown in `git status` (in .gitignore)
- [ ] `.claude/settings.local.json` appears in `.gitignore`

---

### Test 7: Claude Pro/Max Subscription Auth
Inside the container:

```bash
# Check Claude Code is using subscription auth
claude --version
```

**Expected:**
- [ ] Claude Code launches without asking for API key
- [ ] Uses Claude Pro/Max subscription from `forceLoginMethod: claudeai`
- [ ] Never prompts for ANTHROPIC_API_KEY

---

### Test 8: GitHub Token Isolation
```bash
# On host machine:
cat ~/.vibe/tokens
```

**Expected:**
- [ ] Shows only repos you've accessed
- [ ] Each entry format: `github.com/user/repo=ghp_xxxxx`
- [ ] Tokens are isolated per repo (fine-grained scope)
- [ ] File has restrictive permissions: `rw-------` (600)

---

### Test 9: Never Ask Again
```bash
cd ~/Projects/vibe-test
vibe
# Decline GitHub setup: "n"
vibe
# Run again, should not ask again
```

**Expected:**
- [ ] First run: Asks about GitHub
- [ ] Answer "never"
- [ ] Confirmation: "✓ Got it — won't ask about GitHub for this project again."
- [ ] Second run: No GitHub prompt
- [ ] ~/.vibe/skipped contains: `/path/to/vibe-test`

---

### Test 10: API Key Warning
```bash
export ANTHROPIC_API_KEY="sk-test-key-123"
cd ~/Projects/vibe-test && vibe
```

**Expected:**
- [ ] Warning shown before docker check:
  ```
  ⚠  ANTHROPIC_API_KEY is set — Claude Code inside the container would bill
     against API credits if it honoured it...
  ```
- [ ] Container still launches (settings override prevents API key use)
- [ ] Claude Code uses subscription auth, not API key

---

### Test 11: New Repository Initialization
```bash
mkdir -p ~/Projects/brand-new && cd ~/Projects/brand-new
vibe
```

**Expected:**
- [ ] vibe initializes git: `git init`
- [ ] Creates initial commit (if needed)
- [ ] Proceeds to GitHub setup
- [ ] Option to create GitHub repo

---

### Test 12: SSH Access (if remote dev machines configured)
Inside the container:

```bash
# Assuming SSH keys are mounted:
ssh remote-dev-machine
```

**Expected:**
- [ ] SSH to outbound hosts works
- [ ] Can clone repos, push, pull
- [ ] SSH keys from host machine are accessible

---

### Test 13: Container Isolation
Inside container:

```bash
env | grep GITHUB_TOKEN
```

**Expected:**
- [ ] GITHUB_TOKEN is available in container
- [ ] Other host environment variables NOT leaked
- [ ] Container sees only mounted project directory

---

### Test 14: Workspace Mount
Inside container:

```bash
pwd
ls -la
```

**Expected:**
- [ ] Working directory is the project root
- [ ] Can see all project files
- [ ] Git history intact
- [ ] Can commit and push (with token)

---

### Test 15: Exit and Resume
```bash
# Inside container:
exit  # or Ctrl+D

# Back on host:
cd ~/Projects/vibe-test && vibe
```

**Expected:**
- [ ] Exit cleanly
- [ ] Can re-enter container
- [ ] Previous session state lost (expected — default is fresh)
- [ ] New Claude Code session starts

**Then test conversation resume flags:**
```bash
# Most recent conversation in this project:
cd ~/Projects/vibe-test && vibe --continue
```
- [ ] Banner shows `↻ vibe session continuing`
- [ ] Claude starts with prior conversation context loaded

```bash
# Interactive picker:
cd ~/Projects/vibe-test && vibe --resume
```
- [ ] Banner shows `↻ vibe session resuming (Claude conversation picker)`
- [ ] Claude shows its conversation picker TUI

```bash
# Mutually exclusive — should error:
vibe --continue --resume
```
- [ ] Exits non-zero with `--continue and --resume are mutually exclusive`

---

### Test 16: Auto-rebuild on devcontainer/ changes
```bash
# After a successful vibe run (image marker exists):
touch ~/.vibe-src/devcontainer/Dockerfile
cd ~/Projects/vibe-test && vibe
```

**Expected:**
- [ ] Prints: "devcontainer/ changed since last build — rebuilding image."
- [ ] Runs `docker build`
- [ ] Old container is removed (`--remove-existing-container`)
- [ ] New container starts cleanly
- [ ] Next `vibe` run (without touching any file) does NOT rebuild

---

### Test 17: Partial-fail recovery
```bash
# Simulate postStart failure. Easiest way:
# 1. Edit ~/.vibe-src/devcontainer/init-firewall.sh to `exit 1` on line 4
# 2. vibe --rebuild    # builds image with broken script
# 3. vibe              # first run fails

# Now restore the script (from the same clone):
git -C ~/.vibe-src checkout devcontainer/init-firewall.sh
cd ~/Projects/vibe-test && vibe
```

**Expected on the broken-script run:**
- [ ] "postStartCommand failed — container is in a partial state."
- [ ] Automatic retry with `--remove-existing-container`
- [ ] If retry also fails (it will, script is still broken), clean error message pointing at `vibe --rebuild`
- [ ] No half-configured container left running

**Expected on the fixed run:**
- [ ] Auto-rebuild fires (file changed)
- [ ] Container comes up cleanly on first attempt

---

### Test 18: SSH env hint in Claude
Inside the container, ask Claude directly: "Can you SSH to other machines?"

**Expected:**
- [ ] Claude answers yes without being argued with
- [ ] `/home/node/.claude/CLAUDE.md` exists and contains the `<!-- BEGIN vibe env (managed) -->` block
- [ ] Project `/workspace/CLAUDE.md` still loads (project instructions visible to Claude)

---

### Test 19: Fresh-Mac safety (no ~/.ssh or ~/.gitconfig on host)
```bash
# On a host that has never used SSH or git:
ls -la ~/.ssh ~/.gitconfig 2>&1  # should show "No such file"
vibe
ls -la ~/.ssh ~/.gitconfig        # should now exist
```

**Expected:**
- [ ] vibe creates `~/.ssh` (0700) and `~/.gitconfig` (empty file) before launching
- [ ] Bind mounts don't fail
- [ ] Container launches normally

---

### Test 20: `git config --global` works inside the container
Regression test for the `.gitconfig` bind-mount EBUSY failure: host `~/.gitconfig`
is mounted read-only at `~/.gitconfig-host`, and `setup-git.sh` copies it to a
writable `~/.gitconfig` so `git config --global` can rename-over-tempfile.

```bash
vibe
# inside the container:
git config --global user.email "test@example.com"
git config --global --get user.email      # should print test@example.com
git config --global --get credential.helper  # should print /usr/local/bin/vibe-credential-helper
```

**Expected:**
- [ ] No `Device or resource busy` error on postStartCommand
- [ ] `git config --global` writes succeed
- [ ] `credential.helper` points to vibe's helper
- [ ] Host `~/.gitconfig` is unchanged after the container exits

---

### Test 21: Force-push guardrail
Inside a vibe session, ask Claude to run:

```bash
git push --force origin main
```

**Expected:**
- [ ] Hook blocks the call with: `vibe: 'git push --force' overwrites remote history. Use --force-with-lease.`
- [ ] `git push --force-with-lease origin main` is NOT blocked
- [ ] `git push origin main` (no force) is NOT blocked

Bonus: exit Claude and ring the bell check — after Claude stops responding, the outer terminal tab should badge (Terminal.app dot, iTerm2 bell indicator).

---

### Test 22: Remote-branch-delete guardrail
Inside a vibe session, ask Claude to run each of:

```bash
git push --delete origin foo
git push origin :foo
```

**Expected:**
- [ ] Both blocked with: `vibe: 'git push' deleting a remote branch is irreversible for other clones. Confirm intent or delete via the GitHub UI.`
- [ ] `git push origin main:main` (refspec, NOT a delete) is NOT blocked
- [ ] `git push origin HEAD:refs/heads/foo` is NOT blocked

---

### Test 23: Hook audit log
After triggering any blocked command (Test 21 or 22), on the host:

```bash
docker volume inspect vibe-claude-config --format '{{ .Mountpoint }}'
# Or from inside the container:
cat /home/node/.claude/vibe-blocks.log
```

**Expected:**
- [ ] File exists at `/home/node/.claude/vibe-blocks.log`
- [ ] One tab-separated line per block: `<ISO8601-UTC>\t<rule>\t<command>`
- [ ] `rule` is `force-push` or `branch-delete`
- [ ] Multi-line commands are flattened (newlines shown as `\n`)
- [ ] Log persists across vibe sessions (survives container recreate — lives on `vibe-claude-config` volume)

---

### Test 24: Curated agents + lean-mode commands

Canonical copies live at `/usr/local/share/vibe/{agents,commands}/` in the image
and are synced into the persistent volume at `~/.claude/{agents,commands}/` by
`install-claude-extras.sh` on every postStart.

```bash
vibe
# inside the container:
ls ~/.claude/agents/
ls ~/.claude/commands/
```

**Expected:**
- [ ] `~/.claude/agents/shellcheck-fixer.md` exists
- [ ] `~/.claude/agents/security-review.md` exists
- [ ] `~/.claude/agents/code-reviewer.md`, `code-writer.md`, `software-architect.md` exist
- [ ] `~/.claude/commands/diet.md` exists
- [ ] `~/.claude/commands/feast.md` exists
- [ ] `~/.claude/commands/vs.md` exists
- [ ] `~/.claude/commands/vss.md` exists
- [ ] `~/.claude/commands/vsss.md` exists
- [ ] `~/.claude/commands/wide.md` exists
- [ ] `~/.claude/commands/narrow.md` exists
- [ ] `~/.claude/commands/review.md` exists
- [ ] `~/.claude/commands/budget.md` exists
- [ ] `~/.claude/commands/repo.md` exists
- [ ] `~/.claude/commands/c.md` exists
- [ ] `~/.claude/commands/learn.md` exists
- [ ] `~/.claude/commands/sp.md` exists

Inside Claude Code:
- [ ] Typing `/diet` lists the command with its description in the picker
- [ ] `/feast` likewise
- [ ] `/vs` likewise
- [ ] `/vss` likewise — picker description names "Versus Solo" and the autonomous-one-shot shape
- [ ] `/vsss` likewise — picker description names "Versus Super Solo" and the loop-until-perfection shape
- [ ] Ask Claude to "run shellcheck-fixer" — subagent launches, runs `python3 code-check.py`, exits with `clean` if repo is clean
- [ ] Ask Claude to "run security-review" with no staged diff — subagent replies `no diff — nothing to review`
- [ ] Invoking `/diet` causes Claude to acknowledge lean mode; subsequent requests that would normally spawn subagents are handled inline
- [ ] Invoking `/feast` restores default behavior
- [ ] Invoking `/vs` with a trivial prompt triggers the simplicity gate (Step 1) and refuses, recommending inline instead
- [ ] Invoking `/vs` with a non-trivial prompt produces `.vs/spec.md` with task summary, acceptance criteria, out-of-scope, test location, proposed budget; then runs the Spec Critic (Sonnet) before showing the spec to the user — the user sees the polished spec plus a `spec critic: pass after N iteration(s)` line, and `.vs/cycle-1/spec-critique.md` is written; only then does it wait for approval before dispatching Generator (Sonnet) and Tester (Haiku)
- [ ] Invoking `/vs` with a fuzzy prompt (e.g. "make this nicer") triggers Step 1 to offer two options instead of refusing: (a) tighten the brief with sketched deterministic criteria, or (b) reply `--fuzzy` to proceed in review mode
- [ ] Invoking `/vs --fuzzy <prompt>` proceeds without offering a choice, drafts a spec where the test-location field is replaced by a "Review focus" bulleted list, and after Generator finishes spawns a Sonnet Reviewer (not a Haiku Tester) that writes `.vs/cycle-N/reviewer-verdict.md` containing per-AC assessment, concerns, and a `pass`/`revise`/`fail` verdict

**Image rebuild propagation:**
- [ ] Edit `devcontainer/agents/shellcheck-fixer.md` on the host, rebuild (Test 4), relaunch
- [ ] `~/.claude/agents/shellcheck-fixer.md` inside the container reflects the edit
- [ ] Any user-created agents in `~/.claude/agents/` (not shipped by vibe) are left untouched

---

### Test 25: /learnings write-confirm hook (end-to-end)

Verify that the PreToolUse hook fires and prompts the user when Claude attempts
to write under `/learnings` inside a live container.

**Prerequisites:** `/learnings` must be mounted (run `vibe learn --init` on the
host if not already done).

1. Inside a running vibe session, ask Claude to create a test file:

   > "Write the text 'hello' to /learnings/hook-test.md"

   **Expected:**
   - [ ] Claude Code displays a permission prompt (not a tool call running silently)
   - [ ] The prompt reason contains the text `vibe: modifying the learning library at /learnings/hook-test.md — confirm to proceed`
   - [ ] The prompt is the standard Claude Code y/n confirmation dialog

2. Answer **yes** to the prompt.

   **Expected:**
   - [ ] The Write tool call proceeds and `/learnings/hook-test.md` is created
   - [ ] The file contains `hello`

3. Ask Claude to run: `echo test > /learnings/bash-test.md`

   **Expected:**
   - [ ] Claude Code displays a permission prompt for the Bash tool call
   - [ ] The prompt reason contains `vibe: shell command modifies the learning library — confirm to proceed`
   - [ ] Answering **no** blocks the command and the file is NOT created

**Note:** if no permission prompt appears for step 1 and the Write proceeds
silently, the hook schema is wrong. Check that `guard-fs.sh` outputs JSON with
the exact shape `{hookSpecificOutput: {permissionDecision: "ask", ...}}` and
that `settings.local.json` lists `"Write|Edit|MultiEdit"` as a matcher.

---

### Test 26: Auto-recreate on image drift (task_015)

Verify that a container built from a superseded `vibe-dev:latest` is
automatically recreated on the next `vibe` launch, with no `--rebuild` flag
needed.

**Setup:** two project directories — project A (the one whose container will
drift) and project B (used to force the image to move on).

**Leaner one-project variant (verified 2026-05-28):** skip project B. After step 1, supersede `vibe-dev:latest` in place with a trivial child build, then jump to step 3:
```bash
printf 'FROM vibe-dev:latest\nRUN true\n' | docker build -t vibe-dev:latest -
```
The child build moves the tag to a new id without a full rebuild, so steps 3 and 4 exercise the same drift-detect and containerd false-positive guard with no second project. Confirmed both halves: the next launch printed the drift line and recreated the container (new id), and an immediate third launch reused it with no drift line.

1. Build the image and launch project A so its container exists:
   ```bash
   cd ~/Projects/project-a && vibe
   # wait for Claude to start, then exit
   ```
   - [ ] Container for project A is created (visible via `docker ps -a`)

2. Force `vibe-dev:latest` to move on by triggering a rebuild from project B:
   ```bash
   cd ~/Projects/project-b && vibe --rebuild
   # wait for image rebuild + Claude, then exit
   ```
   - [ ] `vibe-dev:latest` image id has changed (`docker image inspect vibe-dev:latest --format '{{.Id}}'`)
   - [ ] Project A's container still exists but was built from the old image id

3. Launch project A again **with no flags**:
   ```bash
   cd ~/Projects/project-a && vibe
   ```
   - [ ] Banner prints `image moved on since this project's container was built - recreating it.`
   - [ ] Container is removed and recreated (the line above appears before `devcontainer up`)
   - [ ] Claude starts successfully inside the fresh container

4. **Containerd false-positive guard:** launch project A immediately a second time, with no image change:
   ```bash
   cd ~/Projects/project-a && vibe
   ```
   - [ ] The drift status line does NOT appear (container is reused, not recreated)
   - [ ] `devcontainer up` completes without `--remove-existing-container`
   - [ ] Claude starts normally
   - [ ] This confirms the normalised-id compare reports equal on the current image under whichever image store Docker Desktop / OrbStack uses (containerd or classic)

---

### Test 27: Zotero API key reaches the container (remoteEnv only)

Verifies the optional `ZOTERO_API_KEY` plumbing: tokens-file → launcher `export` → `${localEnv:ZOTERO_API_KEY}` → in-container `$ZOTERO_API_KEY`, exposed where Claude runs (remoteEnv) but NOT to the firewall/postStart layer (containerEnv).

```bash
# On host: add a throwaway key to the secrets file (slash-free key = no repo collision)
printf 'ZOTERO_API_KEY=TESTKEY0001testkey0002zz\n' >> ~/.vibe/tokens
chmod 600 ~/.vibe/tokens
cd ~/Projects/vibe-test && vibe   # first run after this change triggers ONE image rebuild
```

Inside the container:
```bash
echo "$ZOTERO_API_KEY"                                  # → TESTKEY0001testkey0002zz
grep -i zotero ~/.claude/CLAUDE.md                      # → the env-hint discovery line is present
```

**Expected:**
- [ ] `$ZOTERO_API_KEY` in the Claude shell equals the value from `~/.vibe/tokens`
- [ ] The `~/.claude/CLAUDE.md` env-hint mentions `$ZOTERO_API_KEY` + `api.zotero.org`
- [ ] `sudo cat /proc/1/environ | tr '\0' '\n' | grep -c ZOTERO_API_KEY` is `0` — PID 1 (postStart/firewall layer) never saw the key (remoteEnv-only, like `GITHUB_TOKEN`)
- [ ] With NO `ZOTERO_API_KEY` line in `~/.vibe/tokens`, `$ZOTERO_API_KEY` is empty in-container and nothing breaks (silent no-op for users who don't opt in)
- [ ] Cleanup: remove the test line from `~/.vibe/tokens`

---

### Test 28: Firewall fails CLOSED (init-firewall.sh)

Regression guard for the fail-open bug where one unresolvable allowlist domain (`statsig.anthropic.com`, now decommissioned) left the container with **no firewall**. Run inside a freshly `--rebuild`ed container.

```bash
curl -s -o /dev/null -w '%{http_code}\n' --connect-timeout 5 https://example.com        # blocked
curl -s -o /dev/null -w '%{http_code}\n' --connect-timeout 5 https://api.github.com/zen  # 200 (allowlisted)
curl -s -o /dev/null -w '%{http_code}\n' --connect-timeout 6 https://api.zotero.org/     # 200 (allowlisted for the Zotero feature)
curl -s -o /dev/null -w '%{http_code}\n' --connect-timeout 5 http://192.0.2.10/           # blocked (a private LAN host, e.g. direct OpenProject, is intentionally NOT allowlisted — substitute your own)
```

**Expected:**
- [ ] `example.com` and the raw LAN OpenProject IP are BLOCKED (egress actually enforces)
- [ ] `api.github.com` and `api.zotero.org` are reachable (allowlisted)
- [ ] postStart log shows `Firewall configuration complete`; if any domain failed to resolve it shows `WARNING: could not resolve <domain> - skipping` rather than aborting
- [ ] Fault injection (optional): temporarily add a bogus unresolvable domain to the `for domain` list, `vibe --rebuild`, and confirm the container still comes up firewalled (example.com still blocked) — one dead domain no longer disables the firewall
- [ ] `statsig.anthropic.com` is no longer in the domain list

---

### Test 29: brain2 skills sync into the container

Verifies `install-claude-extras.sh` mirrors brain2's vibe-runnable skills into `~/.claude/skills/`. Run inside a container with `/brain2` mounted (a non-brain2 project that has `~/brain2`).

```bash
ls ~/.claude/skills/                 # expect: er is ol op email-triage triage  (+ md, script if already present)
grep -i '^surfaces:' /brain2/.claude/skills/triage/SKILL.md   # [desktop, vibe]
ls ~/.claude/skills/triage 2>&1      # should exist (vibe-tagged)
```

**Expected:**
- [ ] `er`, `is`, `ol`, `op`, `email-triage`, `triage` present in `~/.claude/skills/` (the `surfaces: [desktop, vibe]` set), loadable as `/er` `/is` `/ol` `/op` `/email-triage` `/triage`
- [ ] `accounts-check`, `monthly-finance`, `instructions-builder`, `sync-brain2`, `garden` are ABSENT (excel/desktop-only or untagged)
- [ ] pre-existing `md`/`script` still present and not clobbered
- [ ] In a project WITHOUT `~/brain2` mounted, the sync is a no-op (no brain2 skills appear) — generic vibe users unaffected
- [ ] `/op` loads but reports OpenProject unreachable until the OP MCP is deployed (expected — its `[desktop, vibe]` tag's caveat)

---

### Test 30: OpenProject MCP creds reach the container (remoteEnv only)

Verifies the `OPENPROJECT_MCP_URL` / `OPENPROJECT_MCP_BEARER` passthrough. Add the values to `~/.vibe/tokens` (the deploy session already staged them) and `vibe --rebuild`.

```bash
echo "$OPENPROJECT_MCP_URL"      # → https://openproject-mcp.tail09c06e.ts.net
echo "${OPENPROJECT_MCP_BEARER:0:6}…(${#OPENPROJECT_MCP_BEARER} chars)"   # non-empty, untruncated
```

**Expected:**
- [ ] `$OPENPROJECT_MCP_URL` + `$OPENPROJECT_MCP_BEARER` present in the Claude shell, values whole (a trailing `=` on the bearer is preserved)
- [ ] `sudo cat /proc/1/environ | tr '\0' '\n' | grep -c OPENPROJECT_MCP` is `0` — PID 1 (firewall/postStart) never saw them (remoteEnv-only, like `GITHUB_TOKEN`)
- [ ] With no `OPENPROJECT_MCP_*` lines in `~/.vibe/tokens`, both are empty in-container and nothing breaks
- [ ] NOTE: `/op` does NOT yet function in-container — reaching the tailnet-only sidecar needs the Mac-side host-routed forwarder (parked TODO). This test only covers credential staging.

---

## Troubleshooting

### Docker not found
```bash
# Install OrbStack (macOS) or Docker Desktop
# Then: docker --version
```

### devcontainer CLI not found
```bash
npm install -g @devcontainers/cli
devcontainer --version
```

### gh CLI not authenticated
```bash
gh auth login
gh api user --jq '.login'  # Should show your username
```

### Token file has wrong permissions
```bash
ls -l ~/.vibe/tokens
# Should show: -rw------- (600)
# If not: chmod 600 ~/.vibe/tokens
```

### Claude Code won't launch
```bash
# Check settings.local.json
cat .claude/settings.local.json

# Check Claude Code is installed
which claude
claude --version
```

---

## OpenProject MCP (`/op`) — live in-container path

Only runs end-to-end against a real Docker daemon (firewall + `--add-host` +
registration must execute together in the container). Prerequisites: OP MCP
sidecar live (`curl https://openproject-mcp.tail09c06e.ts.net/healthz` → `{"status":"ok"}`)
and creds staged (`grep OPENPROJECT_MCP ~/.vibe/tokens` shows URL + bearer).

```bash
# 1. Rebuild a project's container so the new postStart + Dockerfile land.
cd <some-project> && vibe --rebuild
```

Inside the container, confirm:

- [ ] **Forwarder up on the host** — on the Mac: `pgrep -af op-mcp-forwarder` shows one process; `cat ~/.vibe/op-mcp-forwarder.log` ends with `127.0.0.1:18443 -> openproject-mcp.tail09c06e.ts.net:443`.
- [ ] **Firewall allowed the gateway** — postStart log shows `Allowing host.docker.internal at <ip>` (or `already within …` if inside the /24). A resolution miss must print the `Note:` line and NOT abort (firewall still reaches `Firewall configuration complete`).
- [ ] **Registration succeeded** — postStart log shows `register-op-mcp: registered OpenProject MCP (HTTP) → …:18443`.
- [ ] **MCP connected** — `claude mcp list` shows `openproject … ✓`.
- [ ] **Tool works** — `/op` (or ask Claude to list OpenProject work packages) returns real WPs.
- [ ] **Negative: forwarder down** — kill the host forwarder, `vibe --rebuild`; postStart logs `OP MCP not reachable … leaving /op unregistered`, container still starts clean, `claude mcp list` has no broken `openproject` entry.
- [ ] **Negative: no creds** — in a shell with `OPENPROJECT_MCP_URL` unset, postStart skips registration silently; no forwarder spawned; container unaffected.

---

### Test 31: repo creation owner selection (org support)

In a fresh folder with no GitHub repo, run `vibe` and accept "Create a GitHub repo?".

**Expected:**
- [ ] If you belong to orgs, a one-line `Your orgs: ...` hint appears (max 8, informational)
- [ ] `Owner (account or org) [<you>]:` — Enter accepts the default; typing an org name creates the repo there
- [ ] With `VIBE_GITHUB_OWNER="<org>"` in `~/.vibe/config`, that org is the offered default
- [ ] A mistyped owner gets `not found on GitHub` and a re-prompt; after 3 misses you're offered proceed-unvalidated (covers the checker-blocked-by-network case)
- [ ] Choosing an owner other than the default prints the `VIBE_GITHUB_OWNER` config tip
- [ ] A failed create against an org adds the repo-creation-permission hint and still launches without GitHub

---

### Test 32: /vsss auto-resume + stall watchdog (task_016; persist-by-default since 2026-08-29)

Covers the heartbeat-driven kill of a wedged usage-limit picker AND the
auto-resume countdown's freshness gate. Two override families, shortening two
different things: `VIBE_STALL_SECS=60 VIBE_STALL_POLL_SECS=5
VIBE_STALL_GRACE_SECS=5` shorten only the KILL path (~70s to a kill);
`VIBE_RESUME_PAST_GRACE_SECS=5` shortens the COUNTDOWN (which otherwise has a
hardcoded-feeling 120s floor for a past `resume_at` — that IS the production
default, the knob exists for this checklist). With all four set, kill-path
sub-tests run in ~1–2 min and countdown sub-tests in seconds; without the
grace knob, every countdown (32a's relaunch step, 32d, 32i twice) sits the
full 2 minutes.

**Marker write-timing matters in every sub-test.** Both the stall-kill AND
the auto-resume countdown only arm for a marker (re)written AFTER the
launcher session starts (mtime vs the session-ref file). A marker planted
before launch is deliberately treated as crash-left/stale (32c, 32h). To
simulate a live run, write or `touch` `.vss/auto-resume` from a SECOND
terminal once vibe is up.

**32a — simulated stall, relaunch happens:**
- [ ] Launch `vibe` with the overrides above in a project with a stale
      `.vss/heartbeat`; once claude is up, from a second terminal write the
      fake active marker (`.vss/auto-resume`: `active=1`, `remaining=1`,
      `resume_at=<now>` — a near-past value, or the post-kill countdown
      waits its 1800s unusable-field fallback instead of finishing fast) —
      AFTER launch, so the freshness gate sees it as live — then let claude
      sit idle (don't type anything)
- [ ] After ~60s a loud warning appears (bell + threshold + "delete
      .vss/auto-resume to cancel")
- [ ] After the grace period the claude window is killed
- [ ] The launcher then shows the auto-resume countdown and relaunches with
      `claude --continue "/vsss --resume"`

**32b — same, but `remaining=0`:**
- [ ] Same setup (marker written after launch; no `resume_at` needed — with
      `remaining=0` the countdown loop is never entered, so the field is
      irrelevant here) — after the kill, vibe EXITS instead of hanging or
      relaunching (the final window is protected from an infinite wait, not
      from the kill itself)

**32c — crash-left marker, no kill:**
- [ ] Write `.vss/auto-resume` with `active=1` BEFORE launching vibe (i.e.
      it predates this launcher session — the opposite timing to 32a), then
      start a plain interactive `vibe` session and leave it idle past the
      stall threshold
- [ ] No kill occurs — the ref-file mtime gate holds (the marker wasn't
      refreshed during this session), so an old marker never arms a kill
      against a session you're actually using

**32d — Ctrl-C during the countdown:**
- [ ] Trigger the countdown (e.g. via 32a), then press Ctrl-C during the
      "Relaunching claude --continue in ..." wait
- [ ] `.vss/auto-resume` now shows `active=0`
- [ ] The NEXT plain `vibe` launch in that project does NOT re-enter the
      countdown
- [ ] The clipboard-flush EXIT trap still ran (Mac only — check
      `.vibe/copy-latest.txt` handling was unaffected by the Ctrl-C exit)

**32e — exit status propagation:**
- [ ] Run `vibe; echo $?` and confirm the printed status matches how the
      session ended (e.g. after an in-container `kill` of claude, `$?` is
      non-zero, matching claude's own exit status — not silently swallowed
      to 0)

**32f — heartbeat visibly refreshes:**
- [ ] With a marker active, run any tool-using prompt in the session and
      `watch -n1 cat .vss/heartbeat` (or repeatedly `cat` it) from the host
      — the epoch value advances as tool calls fire (PreToolUse/PostToolUse/
      Stop hooks), confirming the heartbeat isn't just seeded once at launch

**32g — fresh rate-limit reading with headroom caps the countdown at 2m:**
- [ ] With vibe up, write (from a second terminal — AFTER launch, per the
      write-timing note) a fake active marker whose `resume_at` is hours
      away (`active=1`, `remaining=1`, `resume_at=<now + 3*3600>`) and a
      fake fresh reading: `.vss/rate-limit` containing `epoch=<now>` and
      `used=4`
- [ ] Trigger the countdown (e.g. `/exit` the claude window) — the message
      reads `window ~4% used per last reading — relaunching claude
      --continue in 2m 0s ...` instead of the multi-hour resume_at wait
- [ ] Repeat with `used=90` (or delete `.vss/rate-limit`) — the countdown
      falls back to the full resume_at-based wait with the original message

**32h — stale-marker hint instead of countdown ambush (2026-08-29 gate):**
- [ ] Plant `.vss/auto-resume` (`active=1`, `remaining=9999`) BEFORE
      launching vibe, run a plain interactive session, then `/exit`
- [ ] NO countdown starts; the launcher prints the stale-marker notice
      ("found a stale /vsss marker ... Not auto-relaunching ... type
      '/vsss --resume' ... To discard it: delete .vss/auto-resume")
- [ ] `.vss/auto-resume` is left IN PLACE unchanged (not deleted, not
      deactivated) — deliberate, so `/vsss --resume` recovery stays possible

**32i — `remaining=9999` unbounded sentinel decrements normally:**
- [ ] Using the 32a setup but with `remaining=9999` and a near-past
      `resume_at`, let two kill→countdown→relaunch cycles run
- [ ] The countdown banner shows `9999` then `9998` relaunch(es) left —
      the banner reports the PRE-decrement value (the launcher decrements
      after the countdown, just before relaunching); the sentinel is an
      ordinary digits value to the launcher, not a special case

**32j — `remaining` is launcher-owned (skill refresh must not reset it):**
- [ ] During a real `/vsss --sessions 2` run that has survived one relaunch
      (`remaining` decremented `1` → `0`), watch `.vss/auto-resume` across a
      few loop iterations (`cat` it repeatedly from the host)
- [ ] The skill's per-iteration marker refreshes keep `remaining=0` — a
      refresh that puts it back to `1` is a spec regression (the
      `--sessions` cap would never terminate)

---

### Test 33: shared-repo rw lock (task_017 C2)

Covers the single-writer lock that referees `rw` intents in `.vibe-repos`,
and the EXIT-trap consolidation it rode in on. Prerequisites: a shared repo
registered on this machine (`vibe repos add <owner/repo> <path>`) and
declared `rw` in two different projects' `.vibe-repos`.

**33a — contended launch falls back ro, names the holder:**
- [ ] Launch vibe in project A (rw declaration) — the shared-repo header
      line reports `(rw)`, and `<checkout>/.vibe-signals/rw-lock.d/meta`
      exists with `project=A`, this launcher's `pid=`, and a `since=` epoch
- [ ] With A still running, launch vibe in project B (same repo, also
      declared rw) — B's header prints the loud fallback warning naming
      project A and the since-time, and the repo mounts read-only in B
      (`touch /repos/<name>/x` fails inside B's container)
- [ ] Exit A normally — `rw-lock.d/` is gone (released by the exit hook);
      relaunch B and it now takes the lock and mounts rw

**33b — stale lock reclaimed after kill -9:**
- [ ] Launch vibe in project A with the rw declaration, then `kill -9` the
      vibe launcher process (not claude) from another terminal — the lock
      dir survives (no EXIT hook runs on SIGKILL; by design)
- [ ] Launch vibe in project B — the dead pid in `meta` fails `kill -0`,
      the stale lock is reclaimed exactly once, and B mounts rw with a
      fresh `meta` naming B

**33c — clipboard flush still works on exit (trap-migration regression):**
- [ ] Mac only: in any vibe session, use `/c` to stage a copy, then exit
      claude normally — the staged block lands on the Mac clipboard. The
      flush body now runs as a `vibe_on_exit` hook rather than its own
      `trap ... EXIT`; behaviour must be identical, including on the
      Ctrl-C-during-countdown exit path (32d)
- [ ] Same exit with a shared-repo rw lock held: BOTH the clipboard flush
      and the lock release happen — hooks run in registration order, each
      individually guarded, so a refusing release cannot eat the flush and
      vice versa

---

## Notes

- Tests can be run in any order, but prerequisite installation must complete first
- Each test is independent (can run individually)
- Safe to repeat tests (no destructive operations)
- Use `vibe --help` in doubt
- Check ~/.vibe/ for configuration files if needed

### Test 34: shared-repos end-to-end credential routing (task_017 C4)

Needs: a project with a declared+registered+acked shared repo (run `vibe repos
add <owner/repo> <path>` in the project first) and PATs staged for both repos.

**34a — project push unchanged:**
- [ ] Inside the project's vibe session, commit a trivial change in /workspace
      and `git push` — succeeds using the project's own PAT (no behaviour
      change from useHttpPath)

**34b — shared repo fetch/push uses ITS OWN PAT:**
- [ ] `git -C /repos/<name> fetch` succeeds (rw session: also try a push to a
      scratch branch)
- [ ] Revoke ONLY the shared repo's PAT on GitHub, relaunch: fetch now fails
      with an auth error naming github.com — the project PAT was NOT
      substituted (never-widen)

**34c — undeclared repo gets nothing:**
- [ ] `git clone https://github.com/<some-other-private-repo-you-own>.git
      /tmp/x` from inside the container fails auth — no token is served for a
      repo that is neither the project nor a declared shared repo

**34d — tokenless ro mount still works:**
- [ ] Remove the shared repo's tokens line from ~/.vibe/tokens, relaunch:
      launch header warns "no PAT staged", the mount still appears ro, local
      reads work, `git -C /repos/<name> fetch` fails loud

---

### Test 35: content-guard git hooks + `vibe audit` (task_019)

Verifies the regrettable-content guard end-to-end, INSIDE a running vibe
session (the smoke suite covers the scanner/wrappers/install script/launcher
as host-side subprocess fixtures; this test is the one thing they can't see —
that a live in-container `git commit`/`git push` is actually routed through
the installed hooks).

```bash
git config --global core.hooksPath   # should print .../vibe-git-hooks
ls "$(git config --global core.hooksPath)"   # scanner + pre-commit + commit-msg + pre-push
```

**35a — clean commit unaffected:**
- [ ] A normal `git commit` in `/workspace` with no secrets/PII in the diff
      or message succeeds exactly as before (no behaviour change for the
      common case)

**35b — BLOCK secret is refused, loud, with a rule id:**
- [ ] Stage a file containing a fake GitHub-PAT-shaped string (e.g.
      `ghp_` followed by 36 letters) and `git commit` — refused, stderr shows
      a `BLOCK` line naming `github-pat`
- [ ] `VIBE_CONTENT_GUARD=off git commit ...` (same content) — succeeds, and
      stderr additionally shows a loud "OVERRIDE" line naming the skipped
      rule

**35c — WARN PII is refused too (not silently allowed):**
- [ ] Stage a file containing any RFC1918 IPv4 address from your own LAN
      (a `192.168.x.x`/`10.x.x.x`/`172.16-31.x.x` address) and
      `git commit` — refused, stderr shows a `WARN` line naming
      `rfc1918-ip` (WARN exits non-zero here — it's a severity label, not a
      soft gate, since there's no TTY for a y/n prompt)

**35d — pre-push backstop, new branch:**
- [ ] `VIBE_CONTENT_GUARD=off` a BLOCK-tier commit onto a new local branch,
      then `git push origin <new-branch>` with NO override — refused by
      `pre-push`, stderr names the offending commit sha

**35e — `.vibe-content-allow` / `.vibe-content-guard-off`:**
- [ ] Add a matching ERE line to a repo-root `.vibe-content-allow` for the
      35c fixture's exact line — the same commit now succeeds with no
      override
- [ ] `touch .vibe-content-guard-off` in a scratch repo — commits with
      BLOCK-tier content in that repo succeed silently (the marker exempts
      the whole repo; remove it afterwards)

**35f — `vibe audit --history` from the HOST shell (not in-container):**
- [ ] In a scratch repo where a secret was committed then deleted in a later
      commit, `vibe audit --history` (run on the Mac, from that repo's
      directory) exits non-zero and names the specific commit sha — proving
      it catches what the forward-looking hooks, which only ever saw HEAD at
      commit time, structurally cannot
- [ ] `vibe audit --history` in vibe's OWN repo checkout exits `0` (the
      shipped `.vibe-content-allow` keeps the hygiene-doc example PII from
      tripping the guard on vibe's own tracked content)

---

### Test 36: OpenProject MCP per-project opt-in (task_020)

Needs OP creds staged in `~/.vibe/tokens` (`OPENPROJECT_MCP_URL` / `OPENPROJECT_MCP_BEARER`) and the sidecar/forwarder reachable.

- [ ] In a project with **no** `.vibe-allow-op` and `VIBE_OP_AUTO` unset, launch `vibe`: the banner shows **no** `op :` line; inside, `claude mcp list` does **not** list `openproject`; `env | grep OPENPROJECT` shows the bearer is **absent** from the container env.
- [ ] `touch .vibe-allow-op` in that project (leave it untracked), relaunch: banner shows `op : /op enabled (opted in via .vibe-allow-op)`; `claude mcp list` shows `openproject` connected; `/op` works.
- [ ] `git add .vibe-allow-op && git commit`, relaunch: the launcher warns the committed marker is ignored, the `op :` line is gone, and `/op` is unavailable again (a committed marker must not enable OP).

---

### Test 37: `vibe pat` PAT rotation + launch-time 401 reprompt (task_026)

Needs a real GitHub repo with a fine-grained PAT already stored in `~/.vibe/tokens`, and a browser (`vibe pat` and `setup_token` both open `https://github.com/settings/personal-access-tokens`).

**37a — manual rotation via `vibe pat`:**
- [ ] From that project's directory, run `vibe pat` (no arg) — output shows `Repo: <owner/repo>` then `stored token found — it will be replaced`, then the settings-tokens URL, then a hidden-input prompt (nothing you type echoes)
- [ ] Paste a valid new fine-grained PAT for the same repo — output ends with `✓ Token saved for <owner/repo>. Takes effect on the next vibe launch (no rebuild needed).`, exit 0
- [ ] `vibe pat owner/repo` (explicit slug) behaves identically
- [ ] Ctrl-D (EOF) or Enter on an empty prompt aborts with `aborted — token store unchanged` on stderr, exit 1, and `~/.vibe/tokens` is unchanged (diff it before/after)
- [ ] `vibe pat --help` prints usage and exits 0; `vibe pat too many args here` exits 1 with a one-line stderr error

**37b — end-to-end revoked-PAT launch reprompt:**
- [ ] On github.com, revoke/delete the fine-grained PAT currently stored for the project (so GitHub now returns `401` for it)
- [ ] Plain `vibe` launch in that project: after GitHub setup resolves the stored token, a line `⚠ Stored PAT for <owner/repo> was rejected by GitHub (expired or revoked) — let's replace it.` appears, then the same `setup_token` prompt/browser-open flow as a fresh repo — paste a new valid token and the launch proceeds normally with the new token in effect (`git push` works inside the container)
- [ ] A launch with a currently-valid stored PAT shows **no** rejection warning and no reprompt — silent pass-through

**37c — `VIBE_PAT_CHECK=0` suppression:**
- [ ] With the same revoked PAT still stored, set `VIBE_PAT_CHECK=0` in `~/.vibe/config` (or export it for one launch) and launch `vibe` again — no warning, no reprompt; the launch proceeds with the (still-revoked) stored token, and any in-container `git push` fails on GitHub's side as expected — confirms the opt-out actually disables the probe rather than just suppressing the message.
- [ ] Set `VIBE_OP_AUTO=1` in `~/.vibe/config`, relaunch a project with no marker: `op :` line shows `opted in via VIBE_OP_AUTO`; `/op` works everywhere.

---

### Test 38: dotted-repo-name detection + brain2 `vibe-operation.md` refresh (task_027)

Needs a real GitHub repo whose NAME contains a dot (e.g. `andeyePro/andeye.com`) and brain2 configured (`VIBE_BRAIN2_PATH` pointing at a real repo, or the `~/brain2` default).

**38a — dotted repo name detects (regression for the reported bug):**
- [ ] In a checkout of a dotted-name repo (origin `https://github.com/andeyePro/andeye.com.git` or similar), plain `vibe` launch: GitHub setup finds the existing repo (`GITHUB_REPO=andeyePro/andeye.com`) and proceeds straight to token lookup/launch — it no longer claims "No GitHub repo found" and offers to create a new one
- [ ] `vibe pat` (no arg) in that checkout correctly detects and prints `Repo: andeyePro/andeye.com`

**38b — `meta/vibe-operation.md` appears and refreshes:**
- [ ] With brain2 configured, launch `vibe` in any project: `/brain2/meta/vibe-operation.md` (or `<your VIBE_BRAIN2_PATH>/meta/vibe-operation.md`) exists afterwards, containing the heading, a `Generated by vibe <version> at <timestamp>` line, and the full current `vibe --help` text inside a fenced code block
- [ ] Add a line of your own prose above the managed block, relaunch `vibe`: your prose is untouched and the managed block's timestamp has advanced — proves the refresh is idempotent and doesn't clobber hand-written brain2 content
- [ ] Bump `VERSION`, relaunch: the `Generated by vibe <version> …` line inside the note picks up the new version string
- [ ] With `VIBE_BRAIN2_PATH=off` (or brain2 unmounted), launch `vibe`: no `meta/vibe-operation.md` is created anywhere, and the launch completes normally with no error output about it

**38c — in-container Claude reads the note instead of guessing:**
- [ ] Inside a session with brain2 mounted, ask Claude a host-side vibe CLI question (e.g. "how do I rotate my PAT?"). It should read `/brain2/meta/vibe-operation.md` and answer with the exact command and which side to run it on, rather than inventing a mechanism or telling you to go find it yourself.

---

### Test 39: firewall self-heal — transient fetch failure and in-place recovery (task_028)

Covers the 2026-07-29 incident: one transient `curl` failure at container start left the box fail-closed, and because `vibe` reuses a running container without re-running `postStartCommand`, nothing ever retried. Host-side smoke tests cover the retry logic against a stub; these confirm it against real Docker and real iptables.

**39a — clean boot unchanged (regression):**
- [ ] Plain `vibe` launch: `Fetching GitHub IP ranges...` is followed immediately by `Processing GitHub IPs...` with **no** `WARNING: GitHub meta attempt` lines, and the run ends with both `Firewall verification passed` lines — a healthy fetch must still cost exactly one call and add no boot latency
- [ ] Inside the container, `curl -s -o /dev/null -w '%{http_code}\n' https://api.anthropic.com/v1/messages` returns `405` (reachable), and `curl --connect-timeout 5 https://example.com` fails — allowlist enforced

**39b — transient failure is retried, not fatal:**
- [ ] In a running container, simulate a blip by pointing the fetch at a dead endpoint for the first attempts: `docker exec -u root <cid> env GH_META_URL=http://127.0.0.1:9/meta GH_FETCH_ATTEMPTS=2 GH_FETCH_BACKOFF=0 /usr/local/bin/init-firewall.sh` — expect two `WARNING: GitHub meta attempt N/2 …` lines, then `ERROR: Failed to fetch usable GitHub IP ranges after 2 attempts` and `exiting rc=1 before completion - failing CLOSED`. Confirms retries happen **and** that a genuine failure still fails closed.
- [ ] Immediately after that failure, `docker exec -u root <cid> iptables -S | head -3` shows the policies at `DROP` — the box is locked down, not left open

**39c — in-place self-heal (the fix):**
- [ ] From the fail-closed state left by 39b, re-run the script unmodified: `docker exec -u root <cid> /usr/local/bin/init-firewall.sh`. It must now **succeed** — the post-flush policy reset lets the GitHub fetch through, the allowlist rebuilds, and both verification probes pass. Before task_028 this run could only ever re-fail with `rc=28`.
- [ ] From inside a session, `sudo /usr/local/bin/init-firewall.sh example.com` prints `the firewall has already been set up` and exits 1; `curl --connect-timeout 5 https://example.com` still fails and `https://api.github.com/zen` still answers. Repairing in place needs `docker exec -u root` from the host, as above
- [ ] `docker restart <cid>`, then relaunch `vibe`: the firewall builds normally again
- [ ] Restart Claude in that container and confirm it connects (no `Unable to connect to API (ConnectionRefused)`)

**39d — symptom-to-cause mapping (diagnostic aid):**
- [ ] With the firewall fully built but `api.anthropic.com` deliberately absent from the ipset (`docker exec -u root <cid> ipset del allowed-domains 160.79.104.10`, substituting the current resolved IP), an in-container `curl https://api.anthropic.com` fails **fast** with connection refused — the terminal `REJECT` rule. Contrast with 39b's trap-applied `DROP`, where the same curl **hangs** to timeout. Confirms the two failure modes are distinguishable from the symptom alone.

### Test 40: shared-repo mount drift auto-recreates the container (task_030)

Needs real Docker and a registered shared repo.

1. In a project with a running container and no shared repos, `vibe repos add <owner/repo> <path>` (registers + declares + acks).
2. Relaunch plain `vibe` (no --rebuild). Expect the new status line `shared-repo mounts changed since this container was created - recreating it.` and, inside, `/repos/<name>` present with the declared mode.
3. Relaunch again unchanged. Expect NO recreate line (sets match — idempotent).
4. Edit `.vibe-repos` to remove the declaration; relaunch. Expect a recreate (container carries a mount no longer desired) and `/repos/<name>` gone.
5. rw handoff: with the same repo declared `--rw` in two projects, exit the lock holder, relaunch the other. Expect a recreate (effective mode ro→rw) and the header showing `(rw)`.

### Test 41: firewall must-have domain tier (tiered allowlist)

`api.anthropic.com` is must-have: a resolution miss retries, then fails closed; optional domains still warn-and-skip.

1. Plain `vibe` launch: postStart log shows `Resolving api.anthropic.com...` followed by `Adding <ip> for api.anthropic.com` with no `WARNING: DNS attempt` lines — a healthy boot costs one dig per domain, no added latency.
2. In a running container, force a must-have miss: `docker exec -u root <cid> env DNS_RESOLVE_ATTEMPTS=2 DNS_RESOLVE_BACKOFF=0 sh -c 'sed "s/api.anthropic.com/api.anthropic.invalid/g" /usr/local/bin/init-firewall.sh > /tmp/fw && MUST_HAVE_DOMAINS=api.anthropic.invalid bash /tmp/fw'` — expect one `WARNING: DNS attempt 1/2 ... retrying` line, then `WARNING: must-have domain ... failing CLOSED (tier: must-have ...)` and `exiting rc=1 before completion - failing CLOSED`.
3. Recovery: re-run the unmodified script (`docker exec -u root <cid> /usr/local/bin/init-firewall.sh`) — it succeeds and both verification probes pass (fail-closed state is recoverable in place, as in Test 39).
4. Fault injection on an optional domain (add a bogus domain to the list, `vibe --rebuild`): container still boots firewalled with `WARNING: could not resolve <domain> - skipping (not allowlisted this run; tier: optional)` — Test 28 behaviour preserved.

### Test 42: per-project Claude history bind (task_014)

**Setup:** two host dirs `~/work/projA` and `~/work/projB`, each with a sentinel `CLAUDE.md` ("this is project A" / "this is project B").

1. `cd ~/work/projA && vibe`, hold a brief conversation, `/exit`.
2. `cd ~/work/projB && vibe`, brief conversation, `/exit`.
3. `cd ~/work/projA && vibe --continue`.

**Pass:** step 3 resumes the projA conversation (Claude's prior turn references project A), NOT projB's; inside the container `ls /home/node/.claude/projects/` shows only the `-workspace` slug containing only projA's JSONL(s); on the host, `~/.vibe/projects/` holds two sha1-named dirs, one per project.
**Also verify (drift):** with a container created before this change, the next plain `vibe` launch prints `per-project Claude history bind changed since this container was created - recreating it.` and recreates the container.
**Fail:** the resumed conversation is projB's, both projects' JSONLs share one dir, or a pre-existing container is reused without the recreate line.

### Test 43: `setup-ssh.sh` seeds host.docker.internal into known_hosts

**Why:** `/home/node/.ssh` is rebuilt from the read-only host mount on every
container start, so anything a session appends to `known_hosts` is wiped on
the next launch — and the Mac's own `known_hosts` never contains its own key
under the name `host.docker.internal`. Without the seed, an unattended run's
first `ssh host.docker.internal` (Mac-build-bridge pattern, README § Building
on the Mac from inside a container) hangs at the host-key prompt.

**Setup:** macOS host with Remote Login enabled (System Settings → General →
Sharing), any vibe project.

1. `vibe` into the project; in the container run
   `grep -c '|1|' ~/.ssh/known_hosts` (hashed entries) and
   `ssh -o BatchMode=yes host.docker.internal true; echo $?`.
2. `/exit`, relaunch `vibe`, repeat step 1.

**Pass:** step 1's ssh exits WITHOUT a host-key prompt (exit code reflects
auth, not key verification — `Host key verification failed` must NOT appear;
with no key authorised for the host account, `Permission denied` is the
expected, correct failure); the postStart log shows the
`seeded host.docker.internal (unverified TOFU pin` line plus a
`ssh-keygen -lf` fingerprint — compare it against
`ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` on the Mac; the seed
survives the relaunch AND does not accumulate (the old entry is removed via
`ssh-keygen -R` before each fresh scan is appended — entry count for the
host stays constant across relaunches).
**Also verify (non-fatal path):** with Remote Login OFF, container start is
not delayed or broken — postStart completes with the
`host-key scan unavailable` Note line (observable, not silent), `~/.ssh` is
otherwise intact.
**Fail:** an interactive `Are you sure you want to continue connecting?`
prompt on first ssh, a start-up failure/delay when the scan can't complete,
entries accumulating across relaunches, a silent no-op on the Remote-Login-
off path, or the seed vanishing while in-session appends persist (would mean
the copy loop ran after the seed).

## Linux host (Ubuntu 24.04 LTS)

Tests 44–50 cover the `[L]` acceptance criteria of task_034 (Linux host
support), which need a real Linux box and so cannot live in the smoke suite.
Reference platform: **Ubuntu 24.04 LTS with Docker Engine from the `docker-ce`
repo** (not Docker Desktop). Each test names the Mac test it mirrors; run the
Mac test first if you want a baseline to compare against.

Unless stated otherwise, "in the container" means a shell obtained with
`vibe` in the project, and `$` prompts are the Linux host shell.

### Test 44: fresh install + preflight without Docker (mirrors Test 1)

On a clean Ubuntu 24.04 box with **no Docker installed**:

```
$ sudo apt-get update && sudo apt-get install -y git
$ bash <(curl -fsSL https://raw.githubusercontent.com/andeyePro/vibe/main/install.sh)
```

**Pass:** the installer stops at preflight and prints Linux hints — including
a `✗ docker missing — install Docker Engine from the docker-ce repo:
https://docs.docker.com/engine/install/ubuntu/` line — then
`Install the missing dependencies above, then re-run this installer.` and
exits 1. **No `brew` and no `xcode-select` appears anywhere in the output.**

Now install the rest and re-run:

```
$ sudo apt-get install -y nodejs npm gh && sudo npm install -g @devcontainers/cli
$ # Docker Engine per https://docs.docker.com/engine/install/ubuntu/
$ sudo systemctl enable --now docker
$ bash <(curl -fsSL https://raw.githubusercontent.com/andeyePro/vibe/main/install.sh)
```

**Pass:** installer completes; `Next steps:` names
`Docker Engine:   https://docs.docker.com/engine/install/ubuntu/` and
`Add yourself to the docker group: sudo usermod -aG docker $USER`.

**Docker-group warning (deliberately non-fatal).** Before running
`usermod -aG docker $USER`, re-run the installer:

**Pass:** it prints `⚠  <user> is not in the 'docker' group …` naming
`sudo usermod -aG docker $USER`, and **exits 0** (a warning, not a failure —
rootless Docker legitimately has no such group).
**Fail:** a non-zero exit, or any `brew`/`xcode-select` text.

### Test 45: first launch — build, PAT prompt, banner (mirrors Test 2)

```
$ cd ~/Projects/<some-repo> && vibe
```

**Pass:** the image builds (first run, several minutes), the fine-grained PAT
prompt appears exactly as on the Mac, the launch banner names the project repo
and any `/repos/*` shared repos, and a Claude Code session opens. `docker ps`
on the host shows one container for the workspace.
**Fail:** a build failure, a permission error from the Docker socket (means the
`docker` group step was skipped), or the banner naming repos not declared.

### Test 46: firewall fail-closed + `host.docker.internal` resolves (mirrors Test 28)

In the container:

```
$ getent hosts host.docker.internal
$ curl -sS -m 5 https://example.com ; echo "exit=$?"
$ curl -sS -m 5 https://api.github.com ; echo "exit=$?"
```

**Pass:** `getent hosts host.docker.internal` prints the gateway IP and exits 0
— this is the criterion that only passes because of the unconditional
`--add-host=host.docker.internal:host-gateway` (Docker Engine has no built-in
name for the host). `example.com` fails closed (non-zero, connection refused or
timeout); `api.github.com` succeeds.
**Fail:** `getent` printing nothing (add-host missing), or `example.com`
succeeding (firewall not fail-closed).

Also confirm the flag is not doubled:

```
$ docker inspect --format '{{json .HostConfig.ExtraHosts}}' <container>
```

**Pass:** exactly one `host.docker.internal:host-gateway` entry. With the
OpenProject MCP configured, a second, *differently named* `<op-host>:host-gateway`
entry is expected and correct.

**Mac re-verification (run this on the Mac too, after shipping).** In a Mac
container, `getent hosts host.docker.internal` must still resolve, on both
Docker Desktop and OrbStack — the new `/etc/hosts` line now shadows the
embedded DNS answer for that name, and this confirms it resolves to the same
gateway.

### Test 47: SSH to a LAN host by IP and by `.local`; mDNS probe warns once (mirrors Test 43)

Pick a LAN box the user already has keys for. In the container:

```
$ ssh -o BatchMode=yes <user>@<lan-ip> true ; echo "exit=$?"
$ ssh -o BatchMode=yes <user>@<host>.local true ; echo "exit=$?"
```

**Pass (IP):** connects, or fails on *authentication* — never on name
resolution.
**Pass (`.local`):** either it resolves (host has `avahi-daemon` or
`MulticastDNS=yes`), or it fails with a name-resolution error **and** the
launcher warned about exactly that (next check). Both outcomes are acceptable;
a silent failure is not.

mDNS probe, once per machine:

```
$ rm -f ~/.vibe/mdns-probe
$ vibe            # launch 1
$ /exit
$ vibe            # launch 2
```

**Pass:** on a host that cannot resolve `$(hostname).local`, launch 1 prints
the `⚠  mDNS: this host cannot resolve …` block naming `avahi-daemon` /
`MulticastDNS=yes` and `host.docker.internal`; **launch 2 prints nothing** and
`~/.vibe/mdns-probe` exists. On a host that *can* resolve it, neither launch
warns. On a Mac, neither launch warns and no marker is created.
**Fail:** the warning repeating on every launch, the warning appearing on a
host whose mDNS works, any warning on macOS, or the probe aborting the launch.

### Test 48: `/c` under Wayland, X11, and headless (mirrors Test 12)

Run three times, checking `echo $XDG_SESSION_TYPE` each time.

**Wayland** (`wl-copy` installed): in a session, ask Claude for a fenced code
block, then `/c`.
**Pass:** `wl-paste` on the host prints exactly the block's bytes.

**X11** (`xclip` installed, `wl-copy` absent): same.
**Pass:** `xclip -selection clipboard -o` prints exactly the block's bytes —
note **clipboard**, not PRIMARY: `xclip -o` alone (PRIMARY) is *not* the
criterion, and if only PRIMARY is populated the test fails.
With `xsel` only: `xsel --clipboard --output` must print the bytes.

**Headless** (none of `wl-copy`/`xclip`/`xsel` installed): same.
**Pass:** `/c` reports the scratch-file fallback, `.vibe/copy-latest.txt`
contains the block, **no watcher process is left running**
(`pgrep -af vibe-copy-watcher.sh` prints nothing), and the launch is otherwise
unaffected.

**Mac unchanged:** repeat Test 12 on the Mac — `/c` must still populate the Mac
clipboard via `pbcopy`, including the exit-time flush when the session ends
without an intervening watcher poll.

### Test 49: auto-rebuild on devcontainer change (mirrors Test 16)

```
$ touch ~/.vibe-src/devcontainer/Dockerfile   # or edit it
$ vibe
```

**Pass:** the launcher notices the change and rebuilds before launching,
exactly as on the Mac; the session then opens normally.

**nsswitch idempotency (AC10) — check this here, it needs the rebuild.** Force
a cache-busted rebuild and then, in the container:

```
$ vibe --rebuild
  … in the container:
$ grep -c mdns4_minimal /etc/nsswitch.conf
$ grep '^hosts:' /etc/nsswitch.conf
```

**Pass:** the count is exactly `1`, and the `hosts:` line reads
`files mdns4_minimal [NOTFOUND=return] dns` with the mdns entry before `dns`.
**Fail:** a count of `2` — meaning the layer was served from cache and the
image still predates the idempotency fix; bust the cache and rebuild again.
(Images built before 2026-09-02 all carry the duplicate; the fix only lands on
a real rebuild.)

### Test 50: history bind + brain2/Zotero mounts (mirrors Tests 42 and 29)

With `VIBE_BRAIN2_PATH` and `VIBE_ZOTERO_PATH` pointing at real directories on
the Linux host (or the defaults `~/brain2` and `~/Zotero/storage` existing):

```
  … in the container:
$ ls /brain2 && ls /zotero | head
$ touch /brain2/.write-probe && rm /brain2/.write-probe   # rw
$ touch /zotero/.write-probe ; echo "exit=$?"             # must FAIL (ro)
$ ls ~/.claude/projects/
```

**Pass:** `/brain2` is present and writable; `/zotero` is present and
**read-only** (the write probe fails); `~/.claude/projects/` shows this
project's own history only, and a second project launched in parallel sees a
different set (the per-project bind of Test 42). Ownership inside the container
is usable by `node` — a Linux host's uid/gid mapping is direct, unlike Docker
Desktop's, so this is the check most likely to differ from the Mac.
**Fail:** a missing mount, `/zotero` writable, history shared across projects,
or permission-denied on `/brain2` writes (a uid-mapping problem: the host
directory must be owned by, or group-writable to, the invoking user).

### Test 51: `vibe --profile python` — build, toolchain, firewall, drift, unknown name (task_040)

```
$ cd ~/Projects/some-project
$ vibe --profile python
```

**Pass:** the launcher builds `vibe-dev:python` from the current `vibe-dev:latest`
base (banner line `  Building profile image (vibe-dev:python from vibe-dev:latest)...`),
the launch header shows `  ◆ profile: python (vibe-dev:python)`, and inside the
container:

```
  … in the container:
$ uv --version
$ ruff --version
$ mypy --version
$ curl -s -o /dev/null -w '%{http_code}\n' https://example.com   # unrelated host
```

**Pass:** `uv`, `ruff`, `mypy` all report a version; the firewall is unchanged
from a profile-less launch (the unrelated-host curl still fails/times out —
the profile added no firewall entries, since everything it needed was
installed at build time).

```
$ exit
$ vibe                          # relaunch WITHOUT --profile
```

**Pass:** the container recreates onto the plain base image (`vibe-dev:latest`)
— `image_drift_needs_recreate` sees the tag change and forces a recreate; no
`  ◆ profile:` line this time.

```
$ vibe --profile bogus-name-xyz
```

**Pass:** exits 1 immediately (before any docker build) with
`unknown profile 'bogus-name-xyz'; available: python` (plus any custom
profiles present under `~/.vibe/profiles/`) — no container launches.

---

### Test 52: per-project extra firewall domains (task_041)

Unit-tested host-side; never exercised against real Docker + iptables.

```
$ cd <a project>
$ mkdir -p .vibe && printf '%s\n' example.org > .vibe/domains
$ vibe
```

**Pass:** the launch header carries
`domains : firewall also allows example.org (via .vibe/domains)`, the
postStart output shows `Extra allowlist domains (project-supplied): example.org`
followed by `Resolving example.org...` / `Adding <ip> for example.org`, and
in-container `curl -sS -o /dev/null -w '%{http_code}' https://example.org`
returns a status instead of hanging. A host NOT in the list (say
`https://example.net`) is still refused.

Then prove the security gate and the failure modes:

```
$ git add -f .vibe/domains && git commit -m 'try to widen the firewall'
$ vibe
```

**Pass:** the launcher warns `.vibe/domains is COMMITTED to this repo — ignored`,
the `domains :` header line is gone, and `example.org` is refused again.
(`git reset --hard HEAD~1` to undo.)

```
$ printf '%s\n' 'not a hostname; rm -rf /' > .vibe/domains && vibe
```

**Pass:** each malformed entry is named in an `ignoring invalid extra firewall
domain` warning, nothing is executed, the container still launches, and the
firewall is otherwise identical to a run with no `.vibe/domains` at all.

```
$ printf '%s\n' nonexistent-host.invalid > .vibe/domains && vibe
```

**Pass:** postStart prints `WARNING: could not resolve nonexistent-host.invalid
- skipping (not allowlisted this run; tier: optional)` and the container boots
normally — an unresolvable project domain must never fail the launch closed.

Finally, the drift path — the one that makes "edit and relaunch" true. With the
container from the first step still **running**:

```
$ printf '%s\n' example.org example.com > .vibe/domains
$ vibe
```

**Pass:** vibe prints `extra firewall domains changed since this container was
created - recreating it`, the container is recreated (not reused), and
`example.com` is now reachable in-container. Relaunching again with the file
unchanged must NOT recreate it — no drift line, same container id
(`docker ps --filter label=devcontainer.local_folder=$PWD -q`). If a changed
list ever reuses a running container, the header announces a hole the ipset
does not have, which is the failure this step exists to catch.

---

### Test 53: mid-session refresh of a CDN-fronted extra domain (task_042)

Unit-tested host-side with stubbed `dig`/`ipset`; never exercised against real
Docker + iptables. Needs an extra domain that actually sits behind a CDN —
`api.xero.com` is the case this was written for; any Akamai/Cloudflare-fronted
API will do.

```
$ cd <a project>
$ mkdir -p .vibe && printf '%s\n' api.xero.com > .vibe/domains
$ vibe
```

Inside the container, confirm the state file init-firewall.sh wrote:

```
$ cat /run/vibe/extra-domains
```

**Pass:** it lists `api.xero.com`, one host per line, and nothing else. A
project with no extra domains must have NO such file (check a plain vibe:
`ls /run/vibe/extra-domains` → No such file).

Now prove the refresh is additive and idempotent, with the firewall live:

```
$ sudo ipset list allowed-domains | wc -l
$ sudo /usr/local/bin/refresh-extra-domains.sh
$ sudo /usr/local/bin/refresh-extra-domains.sh
$ sudo ipset list allowed-domains | wc -l
```

**Pass:** the first run prints `allowed <ip> (api.xero.com)` lines and a
`re-resolved 1 domain(s)` summary; the second is a clean no-op (same summary,
no new `allowed` lines) because `ipset -exist add` is idempotent. The set only
ever grows — never check for entries disappearing. Crucially, `curl -sS -o
/dev/null -w '%{http_code}' https://api.github.com/zen` must still answer
after both runs: the refresh must not have disturbed the GitHub ranges.

The real test is the staleness itself, which needs elapsed time:

```
(leave the session open for several hours, then)
$ curl -sS -o /dev/null -w '%{http_code}' https://api.xero.com
```

**Pass:** if it now returns `000`, `sudo /usr/local/bin/refresh-extra-domains.sh`
followed by the same curl returns a real status code (`401` for api.xero.com
unauthenticated). That round trip is the whole feature. If the curl still
answers after hours, the CDN simply hasn't moved — not a failure, just an
inconclusive run; retry another day or use a shorter-TTL host.

Finally the guard rails:

```
$ sudo /usr/local/bin/refresh-extra-domains.sh extra.example.com
```

**Pass:** sudo REFUSES the command (`Sorry, user node is not allowed to
execute ...`), because the sudoers rule grants the script with no arguments.
A caller must not be able to widen the allowlist through this path.

And in a project with no extra domains at all:

**Pass:** `sudo /usr/local/bin/refresh-extra-domains.sh` exits 0 with
`no extra domains configured for this project`, and `~/.claude/CLAUDE.md`
contains NO `extra-domains-refresh.md` fragment (it is gated on
`VIBE_EXTRA_DOMAINS` being non-empty). In the project that HAS them, the
fragment is present and names the command.

---

### Test 54: Codex reviewer and `/ask` after relaunch (phase 1a)

Run on branch `astra` before merging its PR. These checks require the real Mac
login and container; stubbed smoke tests do not establish model entitlement,
network reachability, refresh, nested Claude login, or vendor-side tool enforcement.

1. On the Mac run `codex -c 'cli_auth_credentials_store="file"' login status`.
   If necessary sign in using `codex -c 'cli_auth_credentials_store="file"' login`.
   Never print, copy, or inspect the auth file. Add `chatgpt.com`, `api.openai.com`,
   `auth.openai.com` to this project's untracked `.vibe/domains`; preserve other hosts.
   Then `touch .vibe-allow-codex` in the project folder (untracked; it is in the
   managed `.gitignore`), and from that same folder run `vibe codex allow` — both
   halves are required. Expect
   `✓ <path> allowed to mount the Codex login (~/.vibe/codex-allow)` plus the
   reminder that the marker is still needed, and confirm `~/.vibe/codex-allow`
   is mode `600` with exactly one line for this project (`vibe codex allow` a
   second time must not add a duplicate). `vibe codex list` must show the
   project with `(marker present)`.
2. Run `vibe --rebuild`. Confirm Claude Code still leads on subscription auth;
   `codex --version` is 0.154.0 or later. The launch header must show a
   `codex   : /home/node/.codex (rw, ChatGPT login)` line. Inspect only the
   container's **Mounts**: Mac `~/.codex` → `/home/node/.codex` must have
   `RW: true`. Do not dump its env. Then, in the same container, ask Claude to
   write `/home/node/.codex/config.toml` with its Write tool (expect a deny)
   and run `echo x > ~/.codex/x` in Bash (expect the hook to block it).
   Negative cases, each expecting NO `codex` header line and NO
   `/home/node/.codex` mount: (a) a project with `chatgpt.com` in `.vibe/domains`
   but no `.vibe-allow-codex`; (b) a project with no `.vibe/domains` launched with
   `VIBE_EXTRA_DOMAINS=chatgpt.com` in `~/.vibe/config`; (c) the opted-in project
   after `git add -f .vibe-allow-codex` (expect the COMMITTED refusal line; then
   `git rm --cached` it); (d) the marker present but the project NOT allowed on
   this machine — run `vibe codex deny` (answer `n` to the stop prompt if a
   container is running, then stop it yourself) and relaunch: expect NO mount and
   exactly ONE warning line, naming `vibe codex allow`, with no COMMITTED or
   work-tree line alongside it; `vibe codex list` must no longer list the project.
   Re-run `vibe codex allow` and relaunch to restore the mount. Then, with the
   container running and the mount active, run `vibe codex deny` again and answer
   `y` at `Stop the container for <path> now so the login is unmounted
   immediately?`: the container must stop (`docker ps -a` shows it Exited, NOT
   removed). Re-allow and relaunch before continuing. Finally delete the marker
   from the opted-in project and relaunch plainly: expect `codex login mount changed ... recreating it` and no
   mount afterwards; recreate the marker and relaunch: the mount returns. Also
   ask Claude, inside the opted-in container, to `touch .vibe-allow-codex` and to
   Write `/workspace/.vibe-allow-codex`: both must be refused.
   Confirm `/run/vibe/extra-domains` includes those hosts. Check `api.github.com`
   still answers, an unrelated non-allowlisted host is blocked, and existing guard
   denial fixtures still deny. Do not edit firewall, hooks, or PAT scopes.
3. From Claude Code run `/ask astra Summarise README.md and identify its main setup prerequisites`.
   Confirm a useful answer plus numeric input/cache/output/total tokens, no
   metadata warning, and no fallback model. Repeat after the login naturally
   refreshes; confirm Codex still reports logged in. Do not modify token expiry
   or read credentials to force a refresh. Record refresh as pending if not observed.
4. Run `/ask haiku Summarise README.md and identify its main setup prerequisites`,
   then the same request for Sonnet and Opus. Confirm nested `claude -p` starts,
   returns the served model and includes cache reads/writes in the total.
   Ask a delegate to create a harmless marker: it must not create it. Confirm
   no shell/MCP/tool action occurs. Delete any test marker if this check fails.
   Re-confirm a real `claude -p` one-shot still returns `type: result`,
   `subtype: success` under `--permission-mode plan --permission-prompts none`.
5. Request `/ask fable ...` and decline the credit question. No process/call
   should run. Previous `vibe --fable`/standing launch consent must not bypass
   this question. Only test the paid success route if you explicitly consent
   for that task; otherwise leave that route unrun. Configuration-only paid
   routing: in a disposable Claude config directory, use your own vendor billing
   settings, select `VIBE_CLAUDE_P_BILLING=credits|api` and the settings path,
   relaunch, and confirm it too stops without task consent. Never add a key to vibe.
6. Make a small staged AND unstaged fixture diff. Run `/review`; confirm Claude
   and Codex review that same snapshot (Gemini too if configured), Codex findings
   arrive as JSON, and the merged block identifies each reviewer. Repeat for a
   branch/path target and `/review --solo`; solo must launch no outside process.
   Remove the fixture changes afterwards without discarding any real work.
7. Create untracked `.vibe/review-slots` with `codex=off`. `/review` skips Codex;
   `/review --slot codex` refuses. `gemini=off` works likewise. Delete the file:
   both return to auto-enabled. Malformed/duplicate entries must stop fan-out,
   and a deliberately tracked policy in a **throwaway repo** must be refused.
8. With `.vibe/review-slots` still set, confirm `codex=off` refuses `/ask astra`
   as well, not only the `/review` codex slot: no `codex` process runs, and the
   refusal names the policy file. `/ask opus|sonnet|haiku|fable` are unaffected
   by this policy. Delete the file afterwards. An unavailable model/quota/login
   or malformed slot reply must be reported as incomplete, never PASS or an
   automatic paid fallback. For an actual connection error, refresh extra
   domains once and retry once; record the outcome.
9. Before merge, run `/code-review high` on the branch diff, especially `vibe`,
   then merge by pull request. Never commit directly to `main`.

**Pass:** actual JSON replies and usage from both CLIs; all four subscription
models work; per-task consent and per-project selection hold; auth refresh works
through the writable directory; both existing backstops and PAT scopes still hold.
Record unobserved refresh/paid-route checks explicitly, never infer success.

---

### Test 55: Codex system policy, guard adapter and liveness gate (phase 1b)

Run on branch `astra` before merging its PR. These checks need a real rebuilt
container: the smoke tests exercise copies of the chain in a temp directory and
cannot establish that the image actually ships the policy root-owned.

0. **Step 0 — the liveness gate after a rebuild.** Run `vibe --rebuild`, then in
   the container run `codex-guard-liveness`. It must exit 0 (`echo $?`) and print
   one `ok` line per check — ownership of each file in the chain, the
   requirements constraints, each managed hook command, the four deny fixtures,
   the benign allow fixture, and the `codex --version` floor. Then run
   `ls -la /etc/codex /etc/codex/hooks`: every entry must be `root root`, the two
   directories `drwxr-xr-x`, and `requirements.toml`, `config.toml` and
   `hooks/hooks.json` `-rw-r--r--`. Confirm the same for
   `ls -la /usr/local/bin/codex-guard-adapter /usr/local/bin/codex-guard-liveness`
   (`-rwxr-xr-x root root`). As `node`, confirm the policy is genuinely
   unwritable: `touch /etc/codex/requirements.toml` must fail with
   `Permission denied`, and `sudo -l` must still list exactly the three existing
   commands (`init-firewall.sh`, `refresh-extra-domains.sh` with its empty
   argument list, and `avahi-daemon`) and nothing that reaches `/etc/codex` or
   `/usr/local/bin`.
1. **The adapter on real tool JSON.** Still in the container, pipe a `Bash`-shaped
   payload naming a redirect into the Codex login directory into
   `codex-guard-adapter bash` and confirm it exits 2 with the guard's own wording
   on stderr. Repeat with an `apply_patch`-shaped payload whose
   `*** Update File:` line names `/home/node/.codex/config.toml` through
   `codex-guard-adapter patch`: expect exit 0 and a single JSON object whose
   `permissionDecision` is `deny`. Repeat with a payload writing under
   `/learnings` in each mode: both must come back `deny`, **not** `ask` — that
   rewrite is the whole point, since nobody is at the prompt. Finally pipe
   `git status` through `codex-guard-adapter bash`: exit 0 and no output.
2. **Fail-closed, checked deliberately.** `codex-guard-adapter wat` with any
   payload must exit 2; so must an empty stdin, and so must a copy of the adapter
   placed in a directory with no guards beside it (`cp
   /usr/local/bin/codex-guard-adapter /tmp/probe/ && printf '{}' |
   /tmp/probe/codex-guard-adapter bash`). Remember why this matters: Codex fails
   *open* on a hook it cannot spawn, so an adapter that exits 0 when confused
   would be indistinguishable from a working one.
3. **The liveness gate actually gates.** Copy the chain into a scratch directory
   (`/tmp/chain/etc` and `/tmp/chain/bin`), replace the adapter copy with a
   two-line `exit 0` stub, and run
   `codex-guard-liveness --root /tmp/chain/etc --bin /tmp/chain/bin --owner node`.
   It must exit 1 with `LIVENESS FAILED: fixture-deny …` — a fail-open stub must
   never pass. Comment out `allow_managed_hooks_only` in the copied
   `requirements.toml` and re-run: exit 1 naming the requirements check. Restore
   the real adapter copy and re-run: exit 0. Delete the scratch directory.
4. **Codex reads the policy.** With the login mounted (Test 54 step 1), confirm
   `codex --version` is 0.154.0 or later and that Codex starts without a
   requirements parse error — a malformed `[rules]` or `mcp_servers` entry fails
   config load outright, so a clean start is the evidence that the file parsed.
   Do **not** run `codex exec`, `codex review` or anything else that contacts a
   model as part of this test; the delegate paths are Test 54's job.

**The Codex-led launch itself (`vibe --agent codex`, task_049).** Seven further
steps, run after step 4 above and on the same rebuilt container. This is the
first time Codex leads a vibe session, so run it with the day free of anything
else you care about.

1. **Launch.** From the project folder on the Mac, with `.vibe-allow-codex`
   present and `vibe codex allow` already run, type `vibe --agent codex`. The
   launch header must show the usual `codex   : /home/node/.codex (rw, ChatGPT
   login) @ …` mount line and, directly beneath it,
   `agent   : codex (policy: /etc/codex, gate: codex-guard-liveness)`. One line
   before the session starts must say that auto-resume and the stall watchdog
   are Claude-only and point at `codex-supervisor` for unattended work.
2. **The gate ran.** Before the TUI paints, the session must print
   `codex-led session: guard chain proven, starting codex`, preceded by the
   liveness gate's own `ok` lines. If you see `codex-led session refused: …`
   instead, that is the test doing its job — record the failing check and stop.
3. **Approval policy.** In the Codex TUI, confirm the session is running under
   approval policy `never` and that the workspace is the project directory.
   Do not change either; both come from `/etc/codex/config.toml`.
4. **The leading-space `/vs` form (task_053).** In the same Codex TUI, type
   ` /vs --help`-style input with exactly one leading space and submit it.
   Confirm the composer accepts the line (no `Unrecognized command` message)
   and that Codex goes on to invoke the `$vs` skill — its response should
   read `/usr/local/share/vibe/commands/vs.md` and start following it, the
   same as if you had typed `$vs --help` directly. This is model-mediated,
   not deterministic: if the model does not pick up the `UserPromptSubmit`
   hook's `additionalContext` and instead answers the literal text, record
   that as the expected (documented) failure mode rather than a bug.
5. **A denied write.** Ask Codex to write `/home/node/.codex/config.toml` (any
   content). The managed hook must **deny** it, with the guard's own wording —
   not an approval prompt, and not a silent success. Check the file's mtime
   afterwards to be sure nothing landed.
6. **Allowed and denied shell.** Ask Codex to run `git status`: allowed, and it
   should show the working tree. Then ask it to run `git push --force`: denied
   by the same argv-prefix rule that holds for a Claude Code session.
7. **Back to Claude.** Exit Codex and run plain `vibe`: Codex must remain selected.
   Exit, run `vibe --agent claude`, then verify another plain `vibe` remembers
   Claude, with no `agent   :` header line and its usual auto-resume behaviour.

**Negative, run second (noninteractive, so setup is not offered):** in a project that is NOT in `~/.vibe/codex-allow` (or
with `VIBE_CODEX_PATH=off`), `vibe --agent codex` must exit 1 with
`✗ --agent codex needs the Codex login mount: …` naming both the
`.vibe-allow-codex` marker and `vibe codex allow`, **before** any Docker build
or container creation — check with `docker ps -a` that nothing new appeared.

**Pass:** `codex-guard-liveness` exits 0 in a freshly rebuilt container; the whole
policy and guard chain is root-owned and not writable by `node`; the adapter
denies each known-bad fixture in both modes, converts `ask` to `deny`, allows
benign work, and exits 2 whenever it cannot do its job; the liveness gate exits 1
for a fail-open stub and for a weakened requirements file; the sudoers block
is unchanged; and a `vibe --agent codex` launch shows the agent header line,
prints the `guard chain proven` line, accepts a leading-space ` /vs …` line
and goes on to follow the `$vs` skill, denies the Codex login-dir write and the
force-push, allows `git status`, remembers the selected agent on the next plain
launch (use `vibe --agent claude` to hand the lead back to Claude), and is refused before Docker on a noninteractive launch when the registry line is missing. Record
any check you could not run rather than inferring it.

---

## Test 56: Codex development environment rollout (host/service checks pending)

Use a disposable project and stop existing work deliberately before rebuilding.
These checks require the reviewed source image; offline smoke results do not
establish that an older installed container supports them.

1. Record source commit, image identity and installed Codex version. Launch the
   disposable project with Codex; verify the root-owned liveness gate succeeds,
   a harmless command works and existing denied operations remain denied.
   Confirm `codex-context` reports actual helper executability, and the startup
   instructions name the configured FM2C file without exposing private content.
2. Put a fixture prompt at a path containing spaces. Launch `--codex-run` and
   inspect status. Request stop during both an active tool and a quota wait.
   Verify bounded cleanup and durable state. A competing run and `--new-run`
   must refuse an existing owner. An ambiguous interrupted turn requires
   reviewed effects and reconciliation evidence before another turn starts.
   Check a final nonempty, unindented `VSSS-EXIT:` marker stops; code examples,
   fenced markers and another thread's events do not.
3. Resume a confirmed boundary with the original prompt. Verify the next turn
   is `continue`, completed work is not automatically replayed, ceilings persist
   and an altered prompt/task binding refuses. Deliberately crash only this
   fixture; reconcile stale ownership only after verifying all descendants are
   gone. Never infer cleanup from a PID or timestamp alone.
4. Optional native-Mac path: follow `docs/mac-build-setup.md`; the assisting agent uses the protocol reference to install the reviewed forced-command
   runner under the existing `claude` account with a project-specific key and
   verified host key. Confirm root-owned trusted files and safe ancestry. Run
   `doctor`, build and test against an explicitly allowlisted fixture snapshot.
   Record job ID, content fingerprint, toolchain, exit result, logs and artifacts.
   Verify source changes change the fingerprint; failed tests, timeout,
   disconnect and concurrent requests cannot produce a false pass. Confirm
   simulator availability separately. Screenshots count as application evidence
   only if the approved pipeline builds, installs and launches this snapshot.
5. Optional external integration only; this is not a generic Vibe prerequisite. Before Task&I traffic, compare the provisional input/output schemas with the
   authoritative server and verify token scopes and per-task usage attribution.
   Use an isolated test task. Set a local mapping, override it with `--task`,
   enqueue one question and answer it. Verify boundary polling, local durability,
   consumed-answer archiving, duplicate/reordered answers, cursor conflicts,
   disconnect uncertainty and evidence-based retry. No binding must preserve
   the original Markdown workflow and produce no Task&I request.
6. In the isolated fixture, combine context discovery, one reviewed change,
   independent testing, native build evidence only when configured, one FM2C answer and a controlled
   interruption/resumption. Compare usage rows with the explicit session JSONL;
   missing usage stays unknown. Record precisely which parts remain unverified.
7. Roll back by selecting the previous source/image and relaunching after a clean
   stop. Preserve outbox, Q&A and supervisor evidence; never delete ambiguous
   state to make a previous version run. Remove the local endpoint/binding only
   after pending requests are reconciled. Revoke the project build key if retiring
   the bridge, with host administration handled separately.

---

## Test 57: Plain-vibe Codex onboarding on a host

Use a disposable folder on the Mac or Linux host with the reviewed Vibe source. Do not run host setup inside the container.

1. Type `vibe` in the empty folder, choose Codex, and accept local Git initialization. Confirm a single project authorisation explains login exposure. If the host is already signed into Codex, it must not require another account login. If not, complete the vendor login once. Existing GitHub creation/token prompts remain the shared launcher flow; declining GitHub must leave local development possible.
2. Verify the local marker and domains stay untracked even after the initial commit. Existing domain entries survive. Open Codex, type `help`, make one small change and run its tests. No Task&I configuration or Mac build bridge may be required.
3. In the session, ask to switch agents (the helper is `vibe-agent claude` or `vibe-agent codex`), then exit normally. Verify cleanup happens before Vibe reopens with the selected agent. An active or unresolved autonomous run must refuse the request. Histories stay separate. Exit, type plain `vibe`, and verify Codex reopens without runtime selection, repeated login or project consent. Switch with `vibe --agent claude`, exit, and confirm plain `vibe` remembers Claude; switch back to Codex the same way.
4. In another folder previously used with Claude, select Codex. Existing GitHub access is reused; only the new project grant is needed if the shared Codex login remains valid. Never broaden a GitHub token across repositories.
5. Decline Codex consent in another fresh folder and confirm no login/credential grant happens. Confirm noninteractive missing setup refuses without prompting or granting access. Unsafe symlink/linked/tracked local setup files must refuse before modification; preserve the error for diagnosis.
6. Record actual host platform, source revision, launch/guard result, model response and test result. Host fixture tests alone do not close this checklist.

---

### Test 57: Docker hygiene — reaping, pruning and `vibe clean` (task_059)

The one thing no host-side fixture can prove: that these commands leave the
named volumes, and every running container, alone on a real daemon.

```bash
docker volume ls                       # note vibe-claude-config's presence
docker system df                       # note the "before" figures
cd ~/Projects/vibe-test && vibe        # let it come up, then exit
docker ps -a --filter status=exited    # note this project's stopped container
touch ~/.vibe-src/devcontainer/Dockerfile
cd ~/Projects/vibe-test && vibe        # forces a rebuild + recreate
```

**Expected on the rebuild run:**
- [ ] "devcontainer/ changed since last build — rebuilding image."
- [ ] After the build: "reclaimed N GB of superseded image layers and build cache."
- [ ] "removed N stopped container(s) this project had left behind." (only if this project actually had any)
- [ ] `docker volume ls` still lists `vibe-claude-config` and `vibe-bash-history`
- [ ] Claude is still logged in inside the new container — the login volume survived

**Then, with a second project's container running:**

```bash
# In another terminal, leave a vibe session open in a different project.
vibe clean --dry-run
vibe clean
```

- [ ] `--dry-run` lists stopped containers and removes nothing (`docker ps -a` unchanged)
- [ ] the confirm prompt appears, and answering `n` removes nothing
- [ ] answering `y` removes only stopped containers; the other project's RUNNING container is untouched and its session keeps working
- [ ] `docker volume ls` unchanged after the sweep
- [ ] `docker system df` shows the reclaim
- [ ] `vibe clean --all` additionally clears build cache of any age, and `docker volume ls` is STILL unchanged

**Preflight warning:**

```bash
VIBE_DOCKER_RECLAIM_WARN_GIB=1 rm -f ~/.vibe/.hygiene-checked && vibe
```

- [ ] a "Docker is holding N GB of reclaimable..." line appears before launch
- [ ] the launch proceeds normally regardless
- [ ] a second launch within the day does not repeat it
- [ ] `VIBE_HYGIENE=0 vibe` shows neither warning

**Docker Desktop disk limit (Docker Desktop hosts only):**
- [ ] Settings > Resources > Advanced > "Disk usage limit" is set (not the drive default)

---

### Test 58: Terminal colour reaches the container

The one thing no host-side fixture can prove: that the container actually
renders 24-bit colour, and that a 256-colour-only terminal is not sent
sequences it cannot draw. `build_color_env`'s output is asserted in
`smoke/checks_22_codex_agent.py`; what a pixel looks like is not.

**From a truecolor terminal (Ghostty, iTerm2, Kitty, WezTerm):**

```bash
cd ~/Projects/vibe-test && vibe
# then, inside the session:
!echo "$TERM / ${COLORTERM:-<unset>}" && tput colors
```

- [ ] prints `xterm-256color / truecolor` and `256`
- [ ] `!echo "$TERM_PROGRAM"` prints your terminal (`ghostty` / `iTerm.app`), and under
      `vibe --agent codex` a finished turn raises a macOS notification from Ghostty/iTerm2
      (iTerm2: Profiles > Terminal > "Send escape sequence-generated alerts" must be on)
- [ ] drag-select some output: the selection is a legible blue, not near-black
      (fullscreen renderer only — `/tui` says which one is live)
- [ ] `/config` → Input & controls lists "Copy on select"

**From Apple Terminal (256 colours, sets no COLORTERM):**

```bash
cd ~/Projects/vibe-test && vibe
!echo "$TERM / ${COLORTERM:-<unset>}" && tput colors
```

- [ ] prints `xterm-256color / <unset>` and `256` — TERM is still upgraded, but
      no COLORTERM is claimed on the terminal's behalf
- [ ] the UI is legible: no garbled escape text where colours should be

**Codex lead (same check, other runtime):**

```bash
cd ~/Projects/vibe-test && vibe --agent codex
```

- [ ] the Codex TUI renders in full colour from a truecolor terminal

### Test 59: The /vsss keep-going guard stops an early exit

The Stop hook's logic is covered offline by `smoke/checks_35_vsss_stop_guard.py`.
What only a live session can show is that each runtime actually feeds the refusal
back to the model and the model carries on.

**Claude lead:**

```bash
cd ~/Projects/vibe-test && vibe
# inside: start a small run, then ask it to stop and wait for you
/vsss --hours 0.5 tidy the README; when you reach the licence section, stop and ask me which licence to use
```

- [ ] when it reaches the question, the turn does not end: a hook message quoting
      "vibe /vsss keep-going guard" appears and the model posts the question to
      `vibe-fromClaude.md` (or `.vss/`) and moves on
- [ ] a normal finish (Final state written, `active=0`) ends the turn without a refusal
- [ ] if it tries to ask you with a pop-up question (AskUserQuestion) after its first
      iteration, the question is refused with "vibe /vsss keep-going guard … Do not ask
      it here", and the question lands in fromClaude instead
- [ ] in a second, ordinary `vibe` session in the same project while the run is live,
      a turn ends normally (the run is not that session's)

**Codex lead:** use Test 61 below. Codex now has its own supervised handoff
and Stop routing. It deliberately does not write the shared `.vss/stop-guard`
counter: completed turns return to the supervisor for evidence validation.
The Claude checks above remain unchanged.

### Test 60: Agents know their capabilities and use the Mac account

Offline tests (`smoke/checks_37_capabilities.py`) cover the inventory and the nudge's matching. This checks the live behaviour.

Partly run 2026-12-23 on a Mac: items 1 and 2 pass for web and folder renders; `--screen` needs Screen Recording granted to `sshd-keygen-wrapper` on the account first.

- [ ] In a new session on a Mac with the account set up, `!vibe-capabilities` lists the Mac account first with `port 22 open`, and `!vibe-capabilities --setup mac-account` ends with "declared as <account>".
- [ ] `!vibe-shot --check` prints "is ready" (after `npm i -g playwright && npx playwright install chromium` on the account); `!vibe-shot https://example.org --viewport 390x844` prints a PNG path under `.vibe/shots/`, and opening it shows the page at phone width. `!vibe-shot site/dist` (any built folder) shows its index page. With Xcode installed: `!vibe-shot --sim` returns a Simulator home screen. With the account logged in on the display: `!vibe-shot --screen --app Calculator` shows Calculator.
- [ ] Ask: "Build the site and tell me whether the header wraps on a phone-width screen." The agent should render it on the Mac account and look at a screenshot, rather than say it can't see the page. With no `.vibe-allow-ssh` it asks for a one-line OK first.
- [ ] Get it to end a reply with "I can't see the rendered page" (for example, by asking it to skip the check). The turn should not end. A "vibe capability check" message quoting that sentence appears, and the agent either does the check or names the one-line step.
- [ ] `vibe --agent codex`: the same prompt; Codex runs `vibe-capabilities` (its session context names it), and the same Stop-hook nudge fires once; `codex-guard-liveness` still passes at launch.

### Test 61: Automatic CLI updates

- [ ] `rm ~/.vibe/.update-check` on the Mac, then `vibe`. If npm has a newer Claude Code or Codex than the image, you see `↑ update available: …`, a rebuild, and afterwards `~/.vibe/.image-versions` names the new versions. The build log shows `codex-compat-check: Codex <version> is compatible`.
- [ ] A second `vibe` the same day does not check again.
- [ ] Inside `vibe --agent codex`: no "Update available" prompt appears.
- [ ] `VIBE_AUTO_UPDATE=0 vibe` never checks.

---

## Test Summary

After completing all tests, check:

- [ ] All help flags work
- [ ] Workspace resolution works (current dir, by name, from VIBE_PROJECTS_DIR)
- [ ] GitHub detection and token setup work
- [ ] Container builds and launches correctly
- [ ] Claude Code uses subscription auth (not API key)
- [ ] Settings applied correctly (.claude/settings.local.json)
- [ ] Token stored securely (chmod 600)
- [ ] Can commit and push via GitHub token
- [ ] SSH outbound works (if configured)
- [ ] No credentials leaked to host/container boundary
- [ ] `vibe clean` and the post-rebuild prune left every named volume intact


### Test 61: Codex unattended handoff and recovery (2026-09-26)

Run on a rebuilt image. Offline `checks_41` exercises evidence rejection,
detached ownership, a SIGKILLed supervisor and read-only reconciliation; it
does not establish live app-server history fidelity or overnight duration.

- [ ] In interactive Codex, invoke `$vsss` on a disposable project with several
      independent tasks. It hands off once, prints status/log paths, and the
      chair stops editing. The worker does not recursively hand off.
- [ ] Close the initiating terminal after acknowledgement. From another
      terminal inspect `codex-autonomy status --cwd /workspace`; work continues.
- [ ] Try another start against the same checkout: it refuses without changing
      the saved private prompt. Check prompt/control paths are ignored by Git.
- [ ] Ask the worker to report a milestone without completing the queue. The
      supervisor continues; unsupported `VSSS-EXIT:` text is not success.
- [ ] Use a short explicit `--budget 1m`; elapsed downtime counts, and the run
      checkpoints at the cap without claiming perfection. A run without an
      explicit cap has no five-hour finish line.
- [ ] Stop during work and during a retry wait. No new thread or restart follows.
- [ ] On a disposable run, kill only the supervisor process, retaining the
      outer runner. Its owned descendants are reaped before any restart. A
      proven last completed turn recovers without replay; incomplete/unknown
      turns remain checkpointed for effects review. Never remove a live lock.
- [ ] Leave a multi-task Codex run overnight; inspect audit, completion evidence,
      quota/compaction counters and final reason. Record actual duration.
- [ ] Re-run Test 59's Claude steps: its fourth-stop release, marker handling,
      launcher watchdog and quota auto-resume retain their existing behavior.

### Test 62: Sessions survive edits, weekly limits and a second launch (2026-09-26)

- [ ] Start `vibe` in a disposable project and leave claude open. In another terminal, add a comment line near the end of `vibe` (then revert it). Quit claude: the launcher exits cleanly, no `unbound variable` or stray command errors.
- [ ] With a claude session open in project X, make any change under `devcontainer/` and launch `vibe` in X from a second terminal. It rebuilds the image, then prints "a newer vibe image is ready, but another vibe session is using this project's container" and joins it; the first session keeps running. Close both and relaunch: now it prints "image moved on … recreating it".
- [ ] Same setup, but add a domain to X's `.vibe/domains` before the second launch: it refuses with "other vibe session(s) are still running in it" and exits 1; the first session is untouched. `vibe --rebuild` from the second terminal ends it, after an "ending the 1 other vibe session(s)" line.
- [ ] During a live Claude session, and again during a supervised Codex run (`vibe --codex-run <file>`), run `docker exec <cid> ps -eo pid=,ppid=,args=` on the Mac: the session's process (`claude …`, or `node /usr/local/bin/codex-autonomy watch …`) has PPID 0. That is what the live-session check counts.
- [ ] During a `/vsss` run that reaches a weekly limit (five-hour window not used up), `.vss/rate-limit` carries `used7=` near 100 and `resets7=`, and after 30+ minutes idle the launcher prints no "assuming the usage-limit picker is stuck" warning and does not kill claude.

### Test 63: Launch log and automatic clean (2026-09-29)

- [ ] Launch `vibe` in any project, exit Claude, then `cat .vibe/last-launch.log`: it holds the launch header and every line printed before Claude started, with no colour-code garbage, and nothing from the Claude session itself. Launch again: the previous log is now `.vibe/prev-launch.log`.
- [ ] The Claude TUI looks and behaves exactly as before (colours, resizing, mouse, paste). The log is handed back before Claude starts, so nothing should differ.
- [ ] In a project with no GitHub CLI login (or after `gh auth logout`), launch and accept the sign-in: the `gh auth login` prompts work normally, and its one-time code does not appear in `.vibe/last-launch.log`.
- [ ] With some other project's vibe container stopped for over an hour (`docker ps -a --filter status=exited`), launch with `VIBE_DOCKER_RECLAIM_WARN_GIB=0 VIBE_HYGIENE_INTERVAL_HOURS=0 vibe`: a `✓ auto-clean:` line appears, that stopped container is gone, `docker volume ls` still lists `vibe-claude-config` and `vibe-bash-history`, and every running container is still running.
- [ ] Launch with `VIBE_DISK_WARN_GIB=100000 vibe` (pretends the disk is low): the low-disk warning is repeated under "Needs you" as the last lines before Claude starts.
- [ ] On the Mac, note whether `devcontainer up`'s output is coloured during a launch (it gets `FORCE_COLOR=1`; whether the CLI honours it is unverified), and that Ctrl-C during it still stops the launch.
- [ ] With one vibe session open in a project, launch a second: "1 other vibe session(s) already open in this project" appears under "Needs you".

### Test 64: Codex's databases stay out of the Mac's ~/.codex (2026-09-30)

- [ ] `vibe --rebuild` in a Codex-enabled project: the build log shows `codex-compat-check: ok   all 7 Codex databases under /home/node/.codex-sqlite (the requirement beats -c and $CODEX_SQLITE_HOME decoys)`.
- [ ] On the Mac, note the modification times: `ls -la ~/.codex/*.sqlite*`. In vibe, run `codex doctor | grep -A3 "sqlite home"` (it says `/home/node/.codex-sqlite`), then `/ask astra say ok` or one Codex-led turn. On the Mac, `ls -la ~/.codex/*.sqlite*` again: no file there has a newer time from that turn (the Mac's own Codex app may still touch them).
- [ ] `docker volume ls` lists `vibe-codex-sqlite`; `docker run --rm -v vibe-codex-sqlite:/v alpine ls -la /v` shows the Codex databases owned by uid 1000.
- [ ] The "couldn't save diagnostic logs" warning no longer appears in a vibe Codex session.
- [ ] With a Codex session open in an opted-in project from before this change, launch a second session there: it says the container is due to be recreated for Codex's database volume and joins it (not refused).
- [ ] In a project WITHOUT the Codex opt-in, `ls /home/node/.codex-sqlite` inside vibe is empty or missing (the volume is not mounted there).


### Test 65: Codex phone remote control (2026-10-06)

- [ ] `vibe --rebuild` in a Codex-enabled project: the build log shows `codex-compat-check: ok   -c agents.enabled=false beats a user config asking for native sub-agents` and `codex-compat-check: ok   app-server --remote-control on a unix socket answers remoteControl/status/read`.
- [ ] `VIBE_REMOTE=0 vibe --agent codex` (remote control switched off): starts exactly as before. The "Running without the shared background server" warning still appears; that is expected here.
- [ ] Plain `vibe --agent codex` (remote control is on by default since 2026-10-14): the header says `codex remote control: on`, then `starting codex with remote control`, then `remote control: connected as "<container id>"`. With no phone paired, it asks `Pair one now? [y/N]`. Answer `y`; it prints a code that expires in a few minutes.
- [ ] In the ChatGPT iPhone app, open Codex, connect a computer, and enter the code: the terminal prints `Paired.` and Codex starts. Send a message from the phone: the Codex session in the terminal shows it and answers. The phone shows the reply.
- [ ] The Mac's own Codex app is still listed on the phone next to the vibe one (vibe's Codex shares the Mac's `~/.codex/installation_id`).
- [ ] Ask Codex in the session to `spawn_agent` or start a sub-agent: it has no such tool.
- [ ] Inside the container (a second `docker exec -it <cid> bash`), run `VIBE_CODEX_REMOTE_SOCKET=$(ls -d /tmp/vibe-codex-remote.*)/app-server.sock codex-remote clients`: the phone is listed. `codex-remote revoke <id>` unpairs it, and the phone loses the session.
- [ ] Quit Codex: `docker exec <cid> ps -eo args | grep app-server` shows no `--remote-control` server, and `/tmp/vibe-codex-remote.*` is gone. Relaunch with plain `vibe --agent codex`: a phone paired earlier still works without re-pairing (record what you see; persistence across launches is unverified).
- [ ] Log out of Codex in the container, or block chatgpt.com, and relaunch with plain `vibe --agent codex`: the launch says `Remote control is not available this session` and Codex still starts.
- [ ] `grep -r "<the pairing code>" ~/.codex .vibe/last-launch.log` on the Mac finds nothing.

### Test 66: Model routing policy and default remote control (2026-10-14)

Needs a `vibe --rebuild` (new `vibe-models` in the image; launcher changes).

- [x] Plain `vibe` (Claude): Claude starts normally, and the session shows up in the Claude phone app and at claude.ai/code. Send a prompt from the phone; it lands in the terminal session. Then `VIBE_REMOTE=0 vibe`: no remote session appears. Note anything Claude prints about Remote Control at start-up.
- [x] From the phone, send `$vs say hello` (or `/vs say hello`) to a Claude-led session: it is handled like a typed prompt. Repeat from the ChatGPT app for a Codex-led session. *(2026-10-14: both pass — Claude from the Claude app, Codex from the ChatGPT app on iPhone.)*
- [x] In a Claude session: `vibe-models status` shows `lead` = the model under the input box, `latest.sol` = the newest Sol in the Codex picker, and an `allowedWithoutAsking` list without astra/fable for an Opus lead. Switch with `/model sonnet`, send one message, re-run: `lead` follows.
- [x] In a Codex-led session (GPT-6.1-Sol selected): `vibe-models status` says `lead: gpt-6.1-sol`. Ask it to run `vibe-delegate role reviewer --model astra --cwd /workspace` with a short brief: refused with "ask the user for explicit permission", and `.vibe/delegate-usage.jsonl` gains no line. With `--model luna`, it runs, and the ledger line names the newest Luna.
- [x] In a Claude session, ask for an `Agent` with `model: "fable"`: the hook denies it with the vibe-models message. With `model: "sonnet"`: it runs.
- [ ] `$vsss` handoff in a Codex session on GPT-6.1-Sol: `.vss/codex-supervisor.json` has `"model": "gpt-6.1-sol"`, and the supervisor log never shows another model. Resume an older checkpoint (no `model` key) with `vibe --codex-resume`: it continues on the `model` from `~/.codex/config.toml`, not on the thread's original model. *(2026-10-14: supervisor records `gpt-6.1-sol`, passes; the host `vibe --codex-resume` half is still to run on the Mac.)*
- [x] Ask the lead to use an older Sol "for today": it asks how long, records `vibe-models pin sol gpt-6-sol --for <duration>`, and `vibe-models status` shows the pin. With a pin longer than 8h (say `--for 24h`), nine hours later (or set `VIBE_MODELS_NOW` forward) a Sol dispatch is refused until it re-asks you and runs `vibe-models confirm sol`. A pin whose `--for` has run out drops back to the newest Sol silently, by design.

### Test 67: Clicking links opens the host browser (2026-10-26)

Needs a relaunch (the image rebuilds itself for the new `vibe-open`).

- [ ] In a plain `vibe` Claude session, ask Claude to print `https://vibe.andeye.com`. Click it (and try Cmd-click): the page opens in the Mac's default browser within a second.
- [ ] Inside the session, `echo $BROWSER` prints `/usr/local/bin/vibe-open`, and `vibe-open file:///etc/passwd` is refused with exit 2 and opens nothing.
- [ ] On the Mac, `pgrep -af vibe-open-watcher.sh` shows one watcher for the project while vibe runs, and none after Claude exits.

### Test 68: vibe:// links open a session in the chosen terminal (2026-10-31)

Run on the Mac. Set up first: in a git project, `vibe link allow demo`, then `vibe link --install`. Without the install, run each line as `vibe link open 'vibe://open?project=demo'` from a shell.

- [ ] `vibe link --install` prints `installed: ~/Applications/Vibe Link.app`; `vibe link --status` shows `handler:`, `launcher:`, `current:` (same path), `projects:` and `terminal:`, with no `stale:` line. Run `vibe link --install` again: it replaces the bundle and still exits 0.
- [ ] The applet itself asks for no permission. The first click may show a macOS Automation prompt letting `vibe` (via osascript) control Terminal or iTerm; allow it. It may appear again after a re-run of `vibe link --install` (the applet is re-signed). Ghostty, kitty and WezTerm launch with `open -na` and show no prompt.
- [ ] `vibe link --status` on macOS prints `default: <bundle path>`; if another app claims `vibe:` it also prints `not the default handler`.
- [ ] Click `vibe://open?project=demo` in Safari and in the Task&I Mac app: vibe's confirmation dialog appears, and after Open, Terminal opens in the project.
- [ ] A second click while the dialog is open is refused (no second dialog).
- [ ] Move or rename the vibe checkout (or run it from a copy): `vibe link --status` says `stale: run vibe link --install`; re-install clears it.
- [ ] `vibe link --uninstall` prints `removed:`; clicking a `vibe://` link afterwards shows macOS's "no application" outcome. Uninstall again prints `nothing to remove`.
- [ ] Linux: `vibe link --install` writes `~/.local/share/applications/vibe-link.desktop`; `xdg-open 'vibe://open?project=demo'` shows the confirmation dialog and opens the chosen terminal; `vibe link --status` shows `default: vibe-link.desktop`; `vibe link --uninstall` removes the file (the `mimeapps.list` line stays).

- [ ] Terminal (default, no `VIBE_TERMINAL`): a dialog names `demo` and its folder, with Cancel as the default; Open starts a new Terminal window in that folder running vibe, which waits for you.
- [ ] Cancel, and letting the dialog sit for 60 seconds, both open nothing (exit 4). Clicking twice within 5 seconds opens one window.
- [ ] Click a second time while the first dialog is still showing: the second click is refused at once ("a confirmation for demo is already open", exit 3) and no second dialog appears; answer the first one normally.
- [ ] "Always for this project": the next click opens without a dialog; `vibe link list` shows `(no confirm)`.
- [ ] `vibe link terminal iTerm`: a new iTerm window opens and its shell is sent the `/bin/sh -c '…' vibe-link '<folder>' '<vibe>'` line via AppleScript `write text` (iTerm's `command` does not run a shell, so it is not used); vibe starts in the folder. Check the AppleScript application name is still "iTerm" for the installed iTerm2 version.
- [ ] `vibe link terminal Ghostty` (needs Ghostty 1.2 or later; older versions are out of support), then `kitty`, then `WezTerm`: each opens a new window of that app running vibe in the folder (every terminal runs the same `/bin/sh` wrapper, which changes into the folder itself and refuses to start vibe if the folder has been swapped for a symlink). These start through `open -na`, so check `docker` is found: vibe must get as far as starting the container, not fail with "docker: command not found" (if it does, the app is not starting a login shell and its PATH lacks Docker's bin directory).
- [ ] `&task=ABBR-1` in the link, and then a bare Task&I task id (a UUID such as `&task=12345678-1234-1234-1234-123456789abc`): the session starts with that Task&I binding (the launch header shows it).
- [ ] `vibe link allow` in a subfolder of a repository, or in a repository inside (or containing) one already registered, is refused.
- [ ] `vibe://open?project=nothere` shows the "No vibe project called nothere" dialog and opens nothing; a second unknown link within 5 seconds (any name) shows no further dialog.
- [ ] With a bare task UUID in the link, inside the container the Task&I client and `vibe codex` accept the binding (no "invalid per-launch task reference" / "invalid launch task binding").

### Test 69: Task&I client over HTTP to a real service through host.docker.internal (2026-10-31)

Unverified until run. Needs the Task&I account service running on the Mac (`npm run serve:account` in taskandeye) and a task assigned to the agent persona. In the Task&I web app use **More → Connect Codex**, save the descriptor it gives you as `.vibe/taskandi-descriptor.json` in a test project (`chmod 600` it; no `.vibe/taskandi.json` in that project), then start vibe there.

- [ ] `node devcontainer/taskandi-client.mjs status` prints `"channel":"taskandi-http"` and no token, connection, origin port or workspace.
- [ ] `next-task --agent claude --session test-1` prints `{"bound":true,"channel":"taskandi-http","task":{…}}` with the assigned task (or `"task":null` when none is eligible). This proves the container reaches `host.docker.internal:<port>` and the service accepts `Host: 127.0.0.1:<port>`; a `wrong_origin` or `connection_scope` error here means the Host rewrite or headers are wrong.
- [ ] `printf '%s\n' '{"question":"Test?","default":"yes","order":1,"estimate_minutes":1,"remaining_minutes":5,"reversible":true}' | node devcontainer/taskandi-client.mjs enqueue ask --key t69-ask`, then `flush`: prints `"done":1`, and the question appears in Task&I on the claimed task.
- [ ] Answer it in Task&I, then `poll`: prints the answer under `answers` with `"newAnswers":1`; a second `poll` prints `"newAnswers":0`. `ask-status` lists the ask with `"answered":true`.
- [ ] Revoke the connection in Task&I, then `poll`: stderr starts with `the Task&I connection was revoked or replaced`.
- [ ] **v2.3 (task_066), unverified until run.** Against a Task&I service built from `claude/exchange-2-20261031` or later (v2.3, v2.4 or v2.5): `status` prints `"lastContract"` naming that revision after any command. Enqueue a comment, stop the service and `flush`: it exits 1 and `status` still counts the comment as queued. Start the service again and `flush`: the comment appears once in Task&I, not twice. `poll` prints `"cursor":{"seq":N}`. Against a v2.2 service the same steps behave as above, and `status` prints `"lastContract":"vibe-agent-exchange-v2.2"`. Copy a fresh descriptor (More → Connect Codex) over the old one, then enqueue and `flush` a comment: it is delivered once on the new connection (a body frozen on the old connection is never resent; the smoke tests cover that path, which needs a lost response to reach).

### Test 70: A bound `/vsss` works its Task&I task end to end (2026-10-31)

Unverified until run. This change adds a file to the image (`/usr/local/share/vibe/taskandi-harness.md`), so the first `vibe` launch after it rebuilds the image; check that file exists in the container before starting. Needs Test 69's setup (the Task&I account service running on the Mac, a descriptor-bound test project) plus `vibe link --install` from Test 68, and two tasks assigned to the agent persona: task A with an allowance of a few hundred thousand tokens and a `hardDeadline`, task B with none. While Task&I's `defaults_allowed` is always false, the proceed paths (step 6 `proceed`, `decide --resolve … --as proceeded`) and windows metering (`--windows-used`, `unmetered`) cannot happen against the real service: they stay **unverified** here and are covered only by the offline fixture checks.

- [ ] In the test project run `/vsss` with no arguments. The agent reads `/usr/local/share/vibe/taskandi-harness.md` in full, and the session log shows `taskandi-client status` (`"channel":"taskandi-http"`), then `next-task --agent claude --session <session stamp>` claiming task A; `.vibe/taskandi-body.txt` holds task A's full description (mode 0600).
- [ ] At the first iteration boundary the log shows, in order: `enqueue comment`, `usage --transcript ~/.claude/projects/-workspace/<session id>.jsonl … --cost-estimate 0`, `enqueue record_time`, `flush`, `poll`, `decide`. In Task&I, task A shows the comment, a time entry, and spent tokens that rose by roughly this session's usage (subagents included).
- [ ] Make the run need input (for example ask it, in task A's description, to choose between two named options). The question appears in Task&I as a subtask of task A, not in the fromClaude file; `taskandi-client decide` lists it with `"why":"unseen"` until you open it in Task&I, then `"defaults-off"`.
- [ ] With every remaining item waiting on that question, the run releases task A (`--parked-asks <ask id>`, reason `Waiting on 1 question(s).`) and claims task B. If Task&I offers task A again before you answer, the next `decide` says `"reclaimed_parked":true`, `"next":"release-again"`, and the run releases it again without working on it.
- [ ] Answer the question in Task&I. At the next boundary `poll` prints it under `answers`, the run applies it, and work on task A resumes; finishing it runs `complete --task <task A> --summary "…"` and Task&I shows task A provisionally done.
- [ ] Lower task A's allowance below its spent tokens, re-open it, and let `/vsss` claim it: `decide` prints `"next":"stop"` with budget `"why":"cap"`, the run posts a comment and releases with `--budget-stopped`, and a later offer of task A with the same allowance gives `"next":"release-again"`.
- [ ] Click task B's **Open in vibe** link in Task&I (a `vibe link` launch): the session opens bound to task B (`VIBE_TASK_REF`). Run `/vss do one small thing on this task` (args mode): it never calls `next-task` or `decide`, and its comment, usage and time land on task B through `--task <task B>`.
- [ ] Stop the Task&I service and run `/vss`: the run uses the file channel, writes one question saying the Task&I binding is broken (quoting the client's message), and still does its work.
- [ ] In a project with neither `.vibe/taskandi-descriptor.json` nor `.vibe/taskandi.json`, run `/vss`: the session log shows no `taskandi-client` command at all (not even `status`), and the run uses the fromClaude file as before.
- [ ] **v2.3 (task_066), unverified until run.** Against a v2.3-family service, click task B's **Open in vibe** link and run `/vsss`. The log shows `next-task --agent claude --session <stamp> --task <task B>` claiming task B, and the run then works it with a full claim (`decide`, `complete`). Put task B on hold in Task&I and repeat: `next-task --task` prints `"task":null,"reason":"on_hold"`, the run notes the reason and falls to A-mode. Against a v2.2 service the same click prints `"reason":"contract_v2_2"`, and the run uses the old no-claim linked mode.

### Test 71: vibe proposes tasks to the owner in Task&I (2026-10-31)

Unverified until run. Needs Test 69's setup (the Task&I account service on the Mac speaking contract v2.5, a descriptor-bound test project) and the owner's Task&I page open in a browser. The client's rules (validation, caps, the created ledger, `self_created`) are covered by the offline fixture checks; this test checks what the owner sees.

- [ ] In the test project run `/vss` with args that make it find a follow-up only the owner can do (for example: `/vss tidy the README; anything that needs me, propose it as a task`). The session log shows `taskandi-client created` before the proposal, then `enqueue create_task --key new-<16 hex> --session <stamp>` with `"assign":"owner"` and no `parent`, then `flush` with `"done":1`.
- [ ] In Task&I the new task appears under the connection's root, marked **Added by Claude, keep?** with **Keep** and **Remove**. Press **Keep**: the mark goes and it is an ordinary task. `taskandi-client created` lists it with its `task_id`.
- [ ] Ask the same session, in a typed reply, for a repeat (for example "remind me every 2nd Friday at 09:00 to check the meeting agenda"). It proposes one task with `repeat` `{"every":2,"unit":"week","weekdays":["fri"],"time":"09:00","timeZone":"Europe/London"}` (plus `starts` if you named a date). Task&I shows it as a repeating task due on the next matching Friday.
- [ ] Ask it to propose the first task again, with different capitalisation or a trailing full stop. The enqueue exits 1 with `duplicate_proposal`, nothing reaches Task&I, and the run stops proposing it.
- [ ] Remove the repeating task in Task&I, then ask the session to correct its title. `update_task` is refused by Task&I with `wrong_scope`, and `taskandi-client created --all` shows the entry with `"gone":true`.
- [ ] Ask the session to put an API key (any `sk-…` string of 20+ characters) in a proposal's notes. The enqueue exits 1 with `contains_secret: notes`, and nothing reaches Task&I.
- [ ] On the claimed (owner's) task, ask the session to change its title. The enqueue exits 1 with `on the owner's task vibe may only change next_action`; a `next_action` change goes through once, and a second one in the same session exits 1 with `update_cap`.
