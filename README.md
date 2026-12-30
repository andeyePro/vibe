# Vibe&I

**Beta.** Vibe&I (the command is still `vibe`) is a single-command containerised Claude Code environment. `cd my-project && vibe` and you're in. OpenAI's Codex can lead instead, though vibe works best with Claude (see [Claude or Codex](#claude-or-codex-which-should-lead)).

## What you get

- Claude Code in Anthropic's official devcontainer, firewall whitelist in place.
- One-time Claude **Pro/Max** subscription auth — no API key, no per-token billing.
- One-time per-repo fine-grained GitHub PAT injected as `$GITHUB_TOKEN`; `git push` just works.
- SSH out to remote dev machines (Raspberry Pis, lab boxes, anything you've keyed). Host `~/.ssh` is bind-mounted read-only; a sanitised writable copy lives inside the container.
- Opt-in cross-org learning library via `vibe learn --init` — you pick where it lives, public or private. Capture is manual (`/learn`); when Claude saves a correction that would apply in any project, it offers to promote it to the library, and writes only on your yes. **Security note:** the bind-mount is read-write on macOS regardless of the `readonly` flag (Docker Desktop / OrbStack `fakeowner` quirk), so a PreToolUse hook gates writes — every Write, Edit, or MultiEdit touching `/learnings` prompts for confirmation. Bash redirects, `tee`, `cp`, `mv`, `rm` etc. are hooked too as defense-in-depth (acknowledged bypass classes in `devcontainer/guard-bash.sh`).
- Slash commands, subagents, and Stop hooks pre-installed. Type `/help` once inside to discover them; `/sp` applies Superpowers methodology, `/vs` runs an adversarial coding harness (see below), `/vss` and `/vsss` automate it, `/review` code-reviews any diff, `/ask` delegates a bulk task to another model, `/wide` and `/narrow` toggle how many agents run concurrently. Anything unfamiliar surfaces a one-liner when you first hit it.
- House rules baked into every Claude session via a managed `~/.claude/CLAUDE.md` block — among them: try WebSearch before declaring a URL unreachable, and ask before SSHing out of the container (set `VIBE_SSH_AUTO=1` in `~/.vibe/config`, or `touch .vibe-allow-ssh` in a project, to opt into autonomous SSH per project).
- **Shared repos**: declare a private repo your public project needs live cross-repo access to in a committed `.vibe-repos` file (`owner/repo [ro|rw]`, one per line); `vibe repos add [--rw] owner/repo /path/to/local/checkout` registers where it actually lives on THIS machine (`~/.vibe/repos`, never committed), authorises it for THIS project (`~/.vibe/repos-acks` — a PR editing `.vibe-repos` alone can never mount anything), and mints the repo its own single-repo PAT. It mounts at `/repos/<name>` on the next launch — read-only by default; an `rw` intent is refereed by a per-session single-writer lock in the shared checkout, so two projects can never both write (contention falls back to ro with a loud header line naming the holder). `/repo claim` in a read-only session files a handoff request the rw holder sees in its status line; the holder exits, you relaunch, the lock is yours. Projects with shared repos also get a managed CLAUDE.md fragment teaching the session the seam discipline: code under `/repos/*` is proprietary, never copied into `/workspace`, consumed only via the project's declared interface/feature-flag seam. Community contributors who never registered the repo see nothing at all; a registered-but-broken one (missing checkout, missing token) warns loudly instead of failing silently. `vibe repos list` / `vibe repos remove [--purge]` round it out. Per-repo credential routing means each repo is pushed with its own single-repo PAT (routed via `credential.useHttpPath`) — one repo's token can never touch another.

## Adversarial coding mode `/vs`

`/vs <prompt>` runs the request through an adversarial harness so a Pro/Max plan does more per session with less back-and-forth. An Opus director plays Planner and Evaluator, dispatching independent subagents (Sonnet Spec Critic before any code, Sonnet Generator, Haiku Tester writing immutable tests, or a Sonnet Reviewer when you pass `--fuzzy` for non-mechanical criteria). Generator never sees Tester's tests and vice versa — independence is the point.

`/vs` extends Claude Code's canonical Software Architect / Code Writer / Code Reviewer pattern: Architect splits into Planner + Spec Critic, Reviewer splits into Tester (mechanical) or Reviewer (`--fuzzy`) + Evaluator. Full mapping and flag reference in [`devcontainer/commands/vs.md`](devcontainer/commands/vs.md).

## Claude or Codex: which should lead?

**Use Claude Code unless you have a reason not to.** vibe runs either one as the lead agent, inside the same container, firewall and one-repo token, on the subscription you already pay for. But vibe was built around Claude Code first, and Codex support came later, so vibe works better with Claude than with Codex today. The gaps are in how vibe drives the agent, not in the safety model:

- **Subagents.** Under Claude, `/vs` hands its planner, critic, builder and tester roles to native subagents. Codex's own sub-agents are switched off inside vibe, because vibe's hooks can't see into them. So each role runs as a separate `codex exec` process instead. That works, but it is slower and each role starts cold.
- **Overnight runs.** A Claude `/vsss` run carries on across five-hour usage windows by itself: the launcher relaunches it, a watchdog kills a session that has hung, and a Stop hook stops it ending early. Codex uses a separate supervisor instead: an interactive `$vsss` hands its task to a background worker and gives up the terminal, and `vibe --codex-run` starts one directly. It works, but it is newer and has had far fewer real overnight runs.
- **Commands.** Claude has `/vs`, `/vss`, `/vsss` and the rest as real slash commands. In Codex they are skills spelled `$vs`, `$vss`, `$vsss`. A bare `/vs` can be rejected by Codex's input box.
- **Mileage.** Most of vibe's hours of real use, and most of its manual tests, ran on Claude. Several Codex paths are proven by offline tests but still waiting on a live Mac run ([readiness](docs/codex-readiness.md)).

Pick Codex if you have a ChatGPT subscription and no Claude one, or you want a second vendor's model in the lead for a particular job. Either way, Claude-led sessions can still ask Codex for a second opinion through `/review` and `/ask`.

## How vibe compares

Checked on 2026-10-30: vibe is still the best fit for one developer who wants long, unattended Claude Code runs on their own machine. Nothing else combines local runs with SSH to your LAN, one GitHub token per repo, a default-deny firewall, and an overnight loop that keeps going across usage windows until the job is done. Cloud agents can't reach your LAN. Claude Code's own `/sandbox` and auto mode make bypass-permissions safer on the host, but they don't scope your GitHub access or supervise a multi-hour run. Docker Sandboxes now isolate better than vibe does (a microVM per agent, with the GitHub token kept on the host), and parallel-agent apps like Conductor handle several tasks at once more smoothly. [How vibe compares](docs/alternatives.md) has the full table, the sources and what vibe plans to do about each gap.

## Prerequisites

- macOS 13+ (primary) or Linux — see [Linux hosts](#linux-hosts) below
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) or [OrbStack](https://orbstack.dev)
  - **On Docker Desktop, set a disk limit before you start.** Settings > Resources > Advanced > "Disk usage limit" defaults to the whole drive, so a Docker that grows unchecked can fill the disk — and a disk that fills while Docker is mid-write can corrupt its image store, which is only recoverable by deleting `Docker.raw` and everything in it. 100 GiB is a comfortable cap for vibe. OrbStack grows and shrinks its disk on demand and needs no equivalent step.
- Node.js, then `npm install -g @devcontainers/cli`
- [GitHub CLI](https://cli.github.com) — `gh auth login`
- A Claude **Pro or Max** subscription

## Linux hosts

Reference platform: **Ubuntu 24.04 LTS with Docker Engine** (the `docker-ce`
repo), not Docker Desktop. Fedora/RHEL works the same way with `dnf`.

```bash
# Docker Engine — follow https://docs.docker.com/engine/install/ubuntu/
sudo apt-get install -y git nodejs npm gh
sudo npm install -g @devcontainers/cli
sudo usermod -aG docker $USER   # then log out and back in
gh auth login
bash <(curl -fsSL https://raw.githubusercontent.com/andeyePro/vibe/main/install.sh)
```

The installer runs three extra Linux checks: the Docker daemon is reachable,
your user is in the `docker` group, and `devcontainer` is on `PATH`. The group
check **warns rather than fails** — rootless Docker legitimately doesn't use
that group.

Two Linux-specific things to know:

- **`host.docker.internal`** is how anything in the container reaches the host.
  Docker Engine has no built-in name for the host, so vibe passes
  `--add-host=host.docker.internal:host-gateway` on every launch. This is the
  supported host path on Linux, and it also keeps the Mac build bridge and the
  OpenProject MCP forwarder working identically on both platforms.
- **`.local` (mDNS) names may not resolve.** The image ships
  `avahi-daemon`/`libnss-mdns`, but the Docker bridge NATs multicast, so a
  container's `.local` lookup depends on the host resolver. Install
  `avahi-daemon` on the host, or set `MulticastDNS=yes` in
  `/etc/systemd/resolved.conf` and restart `systemd-resolved`. vibe probes this
  once per machine at launch and warns with the remedy if it fails (marker:
  `~/.vibe/mdns-probe`; delete it to see the warning again). If you'd rather not
  bother, reach the host by `host.docker.internal` and LAN boxes by IP.

**Existing images need one cache-busted rebuild.** Images built before
2026-09-02 carry a duplicated `mdns4_minimal [NOTFOUND=return]` entry in
`/etc/nsswitch.conf` — the Dockerfile's `sed` wasn't idempotent. The fix only
lands on a real rebuild: run `vibe --rebuild` once (cache-busted, so the
nsswitch layer is actually re-run), then confirm with
`grep -c mdns4_minimal /etc/nsswitch.conf` inside the container, which must
print `1`.

Not covered on Linux: the Mac build bridge (below) is macOS-only, as is
`/c` clipboard support beyond Wayland/X11 — headless servers fall back to the
`.vibe/copy-latest.txt` scratch file.

## Install

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/andeyePro/vibe/main/install.sh)
```

The installer clones vibe to `~/.vibe-src`, symlinks `~/bin/vibe`, and prompts for your projects directory. If `~/bin` isn't on your `PATH`, it offers to add it; open a new terminal window afterwards. `vibe` reads the devcontainer definition straight from the clone, so `git -C ~/.vibe-src pull` (or re-running the installer) is all you need to update.

**Hacking on vibe itself?** Clone the repo anywhere and run `./install.sh` from inside the clone — the installer detects the in-place checkout and points `~/bin/vibe` at it directly, so your edits take effect with no separate pull step.

## Usage

`cd` into a project and run `vibe`. First-run teaching happens interactively: GitHub repo detection, fine-grained PAT creation, `git init` for empty folders, the Pro/Max login URL. Nothing to read up on in advance.

**Clicking links opens your Mac's browser.** Claude Code's fullscreen view captures mouse clicks, so a click on a link is handled by Claude Code itself, not by your terminal. Inside the container that used to go nowhere. The container's `BROWSER` is now `vibe-open`, which hands the link to a small watcher the launcher runs on the Mac, and the watcher opens it with `open`. On a Linux desktop host it uses `xdg-open`. Only plain `http`/`https` links are accepted, checked on both sides, and at most three open at once, so nothing in the container can make the host open a file or an app.

`vibe --help` shows the full flag list. Common ones:

- `vibe my-app` — launch a named project from anywhere (uses `VIBE_PROJECTS_DIR`)
- `vibe --rebuild` — force rebuild of the container image
- `vibe --continue` — resume the most recent Claude conversation in this project
- `vibe --resume <uuid>` — resume a specific past conversation
- `vibe --fable` — launch this session on Claude Fable 5 (billing-aware, see below)
- `vibe --model <id>` — launch this session on any Claude model id
- `vibe --agent <claude|codex>` — choose the lead runtime for this launch (default `claude`; see Codex-led sessions below)
- `vibe learn --init` — one-time setup of the cross-org learning library
- `vibe repos add <owner/repo> [path]` — register a private repo this machine mounts read-only at `/repos/<name>` for every project that declares it (`vibe repos list` / `vibe repos remove [--purge]` manage it; see Shared repos above)
- `vibe codex allow|deny|list [path]` — host-side, manage the machine's Codex login-mount consent registry (`~/.vibe/codex-allow`); `deny` also offers to stop that project's container so the login is unmounted at once (see Codex setup below)
- `vibe audit [--history|--staged]` — host-side, scans the current project's full git history (default) or its staged diff for secrets and PII the git-hook layer below can't retroactively catch (see Content guard below)
- `vibe clean [--dry-run|--yes|--all]` — host-side, reclaims the Docker space vibe accumulates: stopped vibe containers, dangling images left by past rebuilds, and old build cache. Named volumes are never removed in any mode, so your Claude login survives it (see Disk hygiene below)

**Phone and web remote control is on by default**, for Claude and Codex alike. A Claude-led launch passes `--remote-control`, so the session also appears in claude.ai/code and the Claude phone app under your own Claude account. A Codex-led launch runs Codex on a vibe-owned app-server that the ChatGPT phone app can drive once you pair a phone (see Codex-led sessions below). Nothing else changes: you still just type `vibe`, and the same `/vs`, `/vss`, `/vsss` (or `$vs`…) prompts work from the phone. `VIBE_REMOTE=0 vibe` launches without it; put `VIBE_REMOTE=0` in `~/.vibe/config` to keep it off. Whoever controls your Claude account, or a phone you paired with Codex, can drive the session with the same reach into the container as you have at the keyboard.

Fresh conversation is the default — durable memory lives in `TODO.md`, `CLAUDE.md`, and Claude's auto-memory, not in resumed conversations (which accumulate compaction debt). `--continue` / `--resume` are opt-in for short-horizon pickup.

### Model selection and Fable 5

`--fable` and `--model <id>` apply per-launch; they don't change the default model Claude Code has persisted in its shared config volume. Set a standing default with `VIBE_MODEL="<id>"` in `~/.vibe/config` (flags win over config). Inside a session, `/model` still works as usual.

Fable 5 is billing-aware: since 8 Jul 2026 it bills usage credits at API list rates ($10/MTok in, $50/MTok out) on top of your subscription. That collides with vibe's subscription-only-spend default, so `--fable` asks before launching (default No, falling back to your default model). Standing opt-in: `VIBE_FABLE_CREDITS_OK=1` in `~/.vibe/config`. Anthropic has said it intends to fold Fable 5 back into subscriptions once capacity allows — the gate can be revisited then.

Getting the most from Fable 5 on a subscription: reserve it for genuinely huge or ambiguous tasks — its edge concentrates in long-horizon complex work, and on small scoped calls Opus is near-parity at zero extra cost. Two placements pay: `vibe --fable` as the session lead for a big ambiguous run, or the `/vs` escalation ladder's top rung (Fable as Generator on a locked spec — compact brief, fresh context, one-shot strength). Either way the mechanical work stays on subscription tiers — `/vs` pins Sonnet/Haiku for its worker roles, `code-writer` and `shellcheck-fixer` pin Sonnet. `/diet` composes well with a Fable session for the same reason.

### Which models delegates use (`vibe-models`)

One policy covers Claude and Codex leads alike (Martin, 2026-10-14), enforced by `vibe-models`, which `vibe-delegate` (the `/ask`, `/review` and Codex-led `/vs` dispatch helper) and a Claude Code hook on `Agent`/`Task` both consult (the hook also reads a subagent definition's own `model:` line):

- **The lead is the model you picked for the conversation.** It is read from that conversation's own transcript, so `/model` mid-session counts. A supervised Codex run (`--codex-run`, or a `$vsss` handoff) leads on the model of the conversation that started it, and names that model on every resume and turn, never the model an old thread happened to start on. A run with no conversation (`vibe --codex-run` from the terminal) uses your Codex default: the top-level `model` line in `~/.codex/config.toml`, which choosing a model in Codex writes. Without one, the run refuses to start rather than guess.
- **A class always means its newest model.** `astra`, `sol`, `luna` and `terra` resolve to the highest version your ChatGPT account's Codex catalog lists; `opus`, `sonnet`, `haiku` and `fable` are Claude Code's own always-latest aliases. There are no hard-coded model ids.
- **Delegates never cost more per token than the lead without your say-so.** Cost order: Astra > Sol > Luna > Terra and Fable > Opus > Sonnet > Haiku, and across vendors the tiers line up by position (that pairing is vibe's assumption, not a published comparison). For a dearer class the lead must ask you first, then pass `--consent-model` for one call or record `vibe-models grant <class> --for 2h`. `/review`'s Codex slot uses the dearest OpenAI class within the lead's tier: Sol for an Opus lead.
- **Older models only when you ask.** The lead asks how long, records `vibe-models pin <class> <model-id> --for <duration>`, and re-asks at the start of each significant task. A pin not re-confirmed within 8 hours stops working until you confirm it (`vibe-models confirm <class>`), and it lapses on its own when its time is up.

`vibe-models status` shows the lead, the newest model per class, what the lead may use unasked, and any pins or grants (kept in the untracked `.vibe/model-policy.json`). Grants and pins are a convention the lead follows after asking you, like `--consent-credits`: the agent could run the command itself, so the value is that every escalation is an explicit, logged, time-boxed step rather than a silent default.

### Language profiles

A profile is a thin child image — `devcontainer/profiles/<name>/Dockerfile`, built `FROM` the base `vibe-dev:latest` image — that adds a language toolchain on top of the base container, never project dependencies. `vibe --profile python` builds (once, then caches) and launches on `vibe-dev:python`, which adds `python3`/`python3-venv`/`python3-pip`, `uv`, `ruff`, and `mypy`. `--profile none` launches on the plain base image and silences the suggestion below.

Astro, React and other JavaScript or TypeScript projects need no profile at all: the base image is already Node 22 with npm. Only the `python` profile ships today; the base build's context includes `profiles/`, which is harmless because the base Dockerfile has no `COPY .`.

Persistent selection, so you don't have to pass the flag every launch: put the profile name on the first line of `.vibe/profile` in the project (wins over config, loses to the flag), or set `VIBE_PROFILE="python"` in `~/.vibe/config` for a machine-wide default. Precedence, first hit wins: `--profile` flag → `.vibe/profile` → `VIBE_PROFILE`.

Custom profiles: drop a `Dockerfile` at `~/.vibe/profiles/<name>/Dockerfile` (same `ARG BASE=vibe-dev:latest` / `FROM ${BASE}` shape) and `vibe --profile <name>` picks it up — a shipped profile of the same name always wins on a clash. `vibe --profile <bogus-name>` exits with an error listing every profile actually available (shipped and custom).

Everything a profile installs happens at **build time**, before `init-firewall.sh` ever runs, so no firewall allowlist entry is needed for a profile's own installer traffic (the built image already has the toolchain baked in by the time the container's network lockdown starts).

### Overnight auto-resume

`/vsss` (inside a session) runs an autonomous loop that persists across five-hour credit windows by default, by writing a `.vss/auto-resume` marker: it keeps going until the task is genuinely complete, not until the window runs out. If the session dies — typically 5-hour-window credit exhaustion — the launcher notices the active marker after `claude` exits, counts down to the estimated window reset (Ctrl-C cancels; deleting the marker deactivates), then relaunches `claude --continue "/vsss --resume"`. `--sessions X` caps the run at X windows total (X-1 relaunches); `--sessions 1` opts out of relaunch for a single-window run. The `/vsss` loop clears the marker whenever it exits cleanly, so finished runs never relaunch. If the container itself has stopped (Docker restarted or crashed under it — a nearly full disk is the usual cause), the launcher does not relaunch into it: it stops the countdown, keeps the marker, and says to run `vibe --continue` and type `/vsss --resume` once Docker is healthy. Claude Code's own `autoContinueAtUsageLimit` (on by default) now waits out a five-hour limit in the open session and carries on, so the launcher's stall watchdog, which kills a session whose activity heartbeat has gone quiet for 30 minutes, stands aside while the status line's last reading shows the window used up and its reset still ahead; it only steps in once that reset is 15 minutes past. Within a window, a Stop hook (`/usr/local/bin/vsss-stop-guard`, wired into both Claude Code and Codex) refuses to let a live run end its turn on a question or a blocker: until the session log records a real exit, the model is told to post the question to the answer file (fromClaude, or FM2C under Codex) and carry on with work that does not depend on it. Ownership is explicit — the marker's `owner=` line must match the session's own id — and it never traps a session: another session, a marker not refreshed for six hours, a pending `AskUserQuestion`, or three refusals in a row with no new commit all let the stop through. The same script also answers Claude Code's `AskUserQuestion` during a live run: a question there would never end the turn and would stand the watchdog down, parking an unattended run until someone came back. So once the run is past its opening questions, the question is refused with the same "post it to fromClaude and carry on" instruction. A hard-escalate that ends the run writes its Final state first and is then asked normally. (Unbounded-by-default since 2026-08-29; before that, omitting `--sessions` meant one window. The flag was `--auto-resume N` — N extra windows — until 2026-07-08.)

### What agents can do, and a Mac account to see with — `vibe-capabilities`

Agents in a container tend to say "I can't see the output" or "I have no browser" when the machine gives them a way. Every vibe container ships `vibe-capabilities`, which lists:
- what the container can do right now, and how;
- what could be switched on, with the exact step;
- what is genuinely out of reach, with the workaround.

Claude and Codex are both told to run it before claiming they can't do something. A Stop hook in both runtimes backs that up: a final message that says "I can't see / run / build…", or asks you for a screenshot, is sent back once with the list.

The capability that matters most is a **dedicated Mac user account for agents** (macOS hosts). An agent SSHes into it to render a page in a headless browser, launch the Simulator, take a screenshot and look at it, all without access to your own account. `vibe-shot <url|folder|file> [--viewport 390x844]` does the common case in one command. It renders a URL the Mac can reach, including `localhost` there, or uploads a built folder and opens its `index.html`, then prints the PNG's path for the agent to open. `vibe-shot --sim [--open <bundle id>]` captures the iOS Simulator, booting an iPhone if needed. `vibe-shot --screen [--app <name>]` captures the account's own screen, which needs that account to be the active user on the display and Screen Recording allowed. `vibe-shot --check` reports which of the three are ready and how to fix the rest. It is declared once per Mac, not per project: a `Host host.docker.internal` / `User <account>` entry in your Mac's `~/.ssh/config` is mirrored into every container, and that is what `vibe-capabilities` reads. `vibe-capabilities --setup mac-account` prints the one-time steps. SSH to it still follows the per-action ask unless a project pre-authorises it (`.vibe-allow-ssh`). The build bridge below is the narrower, locked-down alternative for fixed build and test commands.

### Building on the Mac from inside a container (build bridge) — macOS-only

**macOS-only.** This section describes driving a *Mac* host over SSH from the container; there is no equivalent on a Linux host (nor a need for one — a Linux host's toolchain is generally installable in the image itself).

For projects whose build or test step must run on macOS (Xcode, Mac-only toolchains), a container can drive the Mac over SSH at `host.docker.internal`. The recurring setup, so the next project doesn't re-derive it (timeandeye's `mac-test.sh` is the working precedent):

1. **Enable Remote Login** on the Mac (System Settings → General → Sharing), scoped to the account the build should run as.
2. **Generate a workspace keypair** in-container (e.g. `ssh-keygen -t ed25519 -f /workspace/.vibe/mac-bridge -N ""`) and add the `.pub` to that account's `~/.ssh/authorized_keys` on the Mac — **restricted to the build**, not a full shell: prefix the line with `command="/path/to/build.sh",restrict` (`restrict` implies no-agent-forwarding/no-port-forwarding/no-pty), so the unencrypted key can only ever run the build. Revoke by deleting that `authorized_keys` line and `/workspace/.vibe/mac-bridge`. Keep the private key under `/workspace/.vibe/` — it persists on the bind mount and sits in the managed gitignore block (verify the block exists in `.gitignore`; it's not re-added if deleted, and the content-guard's private-key BLOCK remains the backstop if the key is ever staged). Don't use the host-mounted keys; they're for hosts you already ssh to.
3. **Host key**: nothing to do — `setup-ssh.sh` seeds `host.docker.internal`'s key into `known_hosts` at every container start (the file is rebuilt from the read-only host mount each launch, so in-session appends don't survive; the seed does, being re-scanned and replaced every start). It's an unattended trust-on-first-use pin: the fingerprint is printed in the postStart log — compare it against `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` on the Mac if you want it verified. Unattended runs never hit the first-connect prompt.
4. **Autonomous runs**: the per-action SSH ask still applies. `touch .vibe-allow-ssh` in the project (or `VIBE_SSH_AUTO=1` host-side) to pre-authorise — then **relaunch**: the marker is read at container start, not per-turn, so a mid-session `touch` does nothing. The marker only counts as a **local untracked file in a git work tree** — a committed marker (which would grant autonomous SSH to every clone) is refused with a warning, as is one in a non-git download; `VIBE_SSH_AUTO=1` is the escape hatch for trusted non-git projects. It's also in vibe's managed `.gitignore` block so it stays untracked by default.

Then `ssh -i /workspace/.vibe/mac-bridge <account>@host.docker.internal` runs the pinned build from any session, including overnight `/vsss` loops. Note what the bridge trades away: the first-connect host-key prompt was an incidental last brake on an unattended (or prompt-injected) agent reaching the Mac — with the seed plus a pre-authorised ask there is no interactive step left in the chain, which is exactly why the `command=` restriction in step 2 matters.

### Budget visibility

`/budget` (inside any session) reports month-to-date tokens per model across all vibe sessions on this machine, with estimated Fable 5 credit spend at list rates. Estimates, not invoices — the authoritative credit balance is the Anthropic console.

### Code review on demand

`/review` runs Claude's own code review on the working diff (or a PR, branch, or path you name) and merges in any enabled outside-reviewer slots. It is Claude-only until you opt in, so nothing outside Anthropic is contacted by default. `--solo` makes that explicit; `--comment` is the only way findings post back to GitHub.

The **Gemini** slot is wired and self-enabling: put a key in `~/.vibe/tokens` as `GEMINI_API_KEY=<key>` and add `generativelanguage.googleapis.com` to the project's `.vibe/domains`, and the next launch fans out to it. The key travels by `remoteEnv` only, exactly like your GitHub PAT — it never reaches the firewall or postStart layer — and the slot only ever receives a diff and returns text: no shell, no writes. The allowlist entry goes in `.vibe/domains` rather than the shipped list because Google's endpoint is CDN-fronted, and only per-project domains get the mid-session `refresh-extra-domains.sh` re-resolve. Note that Google Workspace accounts are **not** allocated the Gemini API free tier — a key minted from a Workspace identity needs Cloud billing on its project; a personal Google account is the free-tier route. The **Codex** slot is also wired (setup below), using your ChatGPT subscription through the unmodified Codex CLI. Claude Code remains the lead.

Both outside slots default to enabled when their prerequisites are available. To disable one for this repo, create an **untracked** `.vibe/review-slots` containing `codex=off` or `gemini=off` (one entry per line). Missing entries mean `on`; comments and blank lines are allowed. Invalid, duplicate, symlinked or tracked policy files are refused. `--slot` never overrides `off`; `--solo` skips all outside reviewers. A failed or malformed response is reported as incomplete, never treated as agreement. Two separate switches, two separate jobs: `.vibe/review-slots` `codex=off` is the **OpenAI-egress switch** and also refuses `/ask astra`, not only this `/review` slot, since otherwise project content could still reach OpenAI through `/ask` alone; `.vibe-allow-codex` (below) is the **credential-mount switch**, deciding whether the ChatGPT login directory is bound into the container at all.

### Codex setup and one-shot delegation

For another repo, start with [the short Codex quickstart](docs/codex-quickstart.md). No Task&I service or Mac build bridge is required.

The image carries the latest Codex CLI that passes vibe's compatibility gate. Once a day, `vibe` checks npm for new Claude Code and Codex releases and rebuilds the image on that launch if either moved; set `VIBE_AUTO_UPDATE=0` in `~/.vibe/config` to turn this off. A new Codex is kept only if `codex-compat-check` passes at build time. The check confirms that vibe's locked-down policy still loads with the unhooked features off, that the overnight supervisor's app-server methods still exist, and that the hook events are still there. Otherwise the build falls back to the last version that passed, and that release is not retried. Codex's own in-app "Update now" prompt is switched off, because it cannot write to the image's locked CLI directory. On an interactive host, run `vibe`, choose Codex, and follow its one-time project authorisation/login prompts. Vibe remembers the runtime for that folder, prepares its local opt-in and required domains, and reuses the host ChatGPT login across projects. Existing GitHub access and project setup are shared with Claude. `vibe --agent codex` switches an existing project.

For manual setup or recovery, use Codex's own login with file storage:

```bash
codex -c 'cli_auth_credentials_store="file"' login
codex -c 'cli_auth_credentials_store="file"' login status
```

An existing login held only in the Mac Keychain cannot be mounted into Linux; sign in again with the command above. **Trade-off, stated plainly:** that moves the ChatGPT OAuth token out of the Keychain into a plaintext file (`~/.codex/auth.json`) on your Mac. If you would rather not, skip Codex in vibe; nothing else depends on it.

The login mount is **opt-in per project and off by default**, and there is deliberately no machine-wide switch that turns it on. Interactive onboarding performs the following setup after host confirmation. For manual setup, all three prerequisites remain required:

1. **Log in**, so `~/.codex` exists — vibe never creates that directory itself.
2. **Create `.vibe-allow-codex`** in the project folder only if absent; refuse an existing symlink or non-regular file. The marker must be **untracked** (interactive onboarding adds local Git excludes before the initial commit): a committed marker, or one in a non-git download, is refused, exactly like `.vibe-allow-op`.
3. **`vibe codex allow`** from that same folder, which records the project's canonical path in `~/.vibe/codex-allow` (`chmod 600`, one path per line). `vibe codex list` shows every allowed project and whether its marker is in place; `vibe codex deny` withdraws the grant and offers to stop that project's running container so the login is unmounted immediately rather than at the next launch.

Then relaunch. Step 3 exists because step 2 lives in the project tree, which is exactly the filesystem the container can write: the in-container hooks deny the obvious writes to the marker, but not every shell idiom that could create it, so a prompt-injected session could plant a marker and the user's next launch would bind the token. The registry is the half a container cannot reach — it lives under the Mac's `$HOME` and is never mounted into any container, so **a container cannot opt itself in**. The marker states a request; the registry is the consent, and only you can give it. Removing either half is enough to revoke: the mount needs both on every launch. Network reach is a separate decision: the hosts below go in `.vibe/domains`, so a project can allowlist OpenAI without receiving the token. `VIBE_CODEX_PATH=off` in `~/.vibe/config` disables the mount everywhere, and withdrawing the opt-in recreates an existing container so the token never lingers. Read-write is required because Codex rewrites its auth cache on refresh. Inside the container the Write/Edit hook **denies** every structured write under `/home/node/.codex` and to the marker (a planted `config.toml` could name programs Codex runs on your Mac); the Bash hook blocks the same paths on a best-effort basis, with the same acknowledged limits as the `/learnings` and `/zotero` rules. Nothing in vibe has a reason to touch that directory apart from the codex binary, though the Bash hook cannot enforce that against every idiom. vibe itself never reads, copies or forwards the credential, but the hooks stop writes, not reads: anything running inside an opted-in container can read the token, so opt in only for projects you would trust with your ChatGPT account. The launch header announces the mount (`codex : /home/node/.codex (rw, ChatGPT login)`) whenever it is active, and warns once, in the same header, if that directory's permissions grant group or others any access: run `chmod 700 ~/.codex` on the Mac to fix it, since vibe never changes the mode itself. No OpenAI API key is required or accepted by these delegates.

**Codex's databases stay out of your Mac's `~/.codex`.** Codex keeps seven SQLite databases (state, logs, goals, two memories databases, queue, thread history) in its "sqlite home", which defaults to `~/.codex`. SQLite's locking does not hold between the Codex app on your Mac and a container in Docker's VM, so sharing those files corrupted them: Codex reported "couldn't save diagnostic logs to its local database" and rebuilt its state database once. The image pins `sqlite_home = "/home/node/.codex-sqlite"` as an exact requirement in `/etc/codex/requirements.toml`, which a user or project config and `$CODEX_SQLITE_HOME` cannot override. That path is the `vibe-codex-sqlite` named volume, mounted only into projects that also get the Codex login (the same opted-in group that already shares `~/.codex`; a project without the opt-in can neither read nor seed it). Those containers all run in one Docker VM, where locking works, and the volume survives container recreation. The login, `config.toml` and session transcripts (`~/.codex/sessions`) stay shared with the Mac. What changes is that Codex inside vibe keeps its own goals, memories and thread index (it may rebuild the index from the shared transcripts, so threads started on the Mac can still appear). `codex-compat-check` fails the image build unless `codex doctor` places every database under the pinned path even when a command-line `-c sqlite_home` and `$CODEX_SQLITE_HOME` both point elsewhere, which only an enforced requirement survives. Nothing already in your Mac's `~/.codex` is moved or deleted.

Add these hosts to this project's **untracked** `.vibe/domains`, preserving any existing entries, then relaunch (a plain `vibe` is enough: a changed domain list recreates the container):

```text
chatgpt.com
api.openai.com
auth.openai.com
```

These use the existing per-project firewall mechanism, never the shipped allowlist. `chatgpt.com` serves Codex's subscription backend; `auth.openai.com` serves login/refresh. After a CDN connection failure, run `sudo /usr/local/bin/refresh-extra-domains.sh` and retry once. Model entitlement is checked by the first actual request; no silent downgrade or paid fallback. Every `codex exec`/`claude -p` call the delegate helper makes also appends one line — timestamp, runtime, model, billing and token usage, never the payload or any thread/session id — to the untracked, per-project `.vibe/delegate-usage.jsonl` ledger, which `/budget`'s "Delegated calls" section reports separately from interactive Max/Pro usage.

`/ask astra|sol|luna|terra <prompt>` calls `codex exec -m <newest model of that class>` with a JSON output schema, within the lead's cost ceiling (see "Which models delegates use"); `/ask opus|sonnet|haiku <prompt>` calls `claude -p --model … --output-format json`. Each returns the answer and CLI-reported input/output/cache/total tokens, with Claude's actual served model when supplied. **Delegate bulk payloads, not trivial questions:** measured floors are about **5k tokens per Astra one-shot** and about **3k per `claude -p`** through the helper (tools disabled; a `claude -p` with its full tool set loaded costs about 27k, which the helper never does). Move a large file, long log or big diff in one batch; do small questions in the lead session. Delegates receive only the supplied payload, with shell/tools disabled and no session resume. `/ask fable` requires explicit credit consent for this task; a previous task or launch consent does not count. That gate is a flag the lead passes after asking you, so an autonomous `/vss` run could satisfy it by itself; it is a convention, not a launcher-level prompt like `vibe --fable`.

Claude delegation has its own configurable billing route, independent of the subscription-only lead. In `~/.vibe/config`, set `VIBE_CLAUDE_P_CONFIG_DIR` to an existing container-visible Claude config directory if needed. Default `VIBE_CLAUDE_P_BILLING=subscription` pins `forceLoginMethod: claudeai`. A future `credits` or `api` route requires `VIBE_CLAUDE_P_SETTINGS` pointing at a container-visible settings JSON file; Claude itself reads that file and any `apiKeyHelper` (which is a command Claude runs, so treat that file with the care you give any config that can execute something). This takes configuration changes only, always requires explicit per-task credit consent, and adds no keys to vibe config, source or environment plumbing. Use the vendor's documented billing controls for the selected pool; vibe cannot invent or guarantee a future subscription/credit product. `/ask` reports usage per call, and `/budget` totals those calls in its "Delegated calls" section.

**Codex-led sessions: how the backstops hold.** Everything above is Claude Code leading and Codex answering a single question. When Codex itself leads a session, the same two backstops have to hold with a different runtime behind them, and they do — through a root-owned system policy baked into the image at `/etc/codex/`, not through anything in your Mac's `~/.codex`. `requirements.toml` there is a set of constraints, not defaults: it clamps whatever a user or project config asks for, pins the unhooked tool surfaces off (unified exec's `write_stdin`, the JS REPL, sub-agents, apps), forbids every MCP server with an empty allowlist, disables hosted web search — which the firewall cannot see, since it is fetched by OpenAI rather than by this container — and declares `/etc/codex/hooks` the only place hooks may come from, so a project cannot add or disable one. Those managed hooks run `codex-guard-adapter`, which feeds Codex's `PreToolUse` JSON into the **same, unmodified** `guard-bash.sh` and `guard-fs.sh` the Claude Code hooks use (Codex's hook names are already Claude-shaped: `Bash` with `tool_input.command`, `apply_patch` aliased `Write`/`Edit`), and turns every `ask` into a `deny` — an unattended session has nobody to answer a prompt, so the safe answer is no. Stated plainly: **Codex's own sandbox cannot run here.** It is bubblewrap, it needs unprivileged user namespaces, and the container does not have them, so a mode below `danger-full-access` would fail every tool call rather than contain it. What holds instead is the container boundary, the firewall, root ownership the `node` user cannot touch, an argv-prefix exec policy for force-pushes, and those hooks — exactly the set that already holds a Claude Code session under `--permission-mode bypassPermissions`. Because Codex fails *open* when a hook binary cannot be spawned, `codex-guard-liveness` exists to refuse that silence: it checks every file in the chain for root ownership and permissions, then pushes real known-bad calls through the real adapter and requires real denials before a Codex-led session is considered safe to start. `docs/codex-tool-inventory.md` lists every Codex tool at the pinned version against the layer that mediates it, including the two rows that are honestly marked unmediated.

**Skills in a Codex-led container.** `$vs`, `$vss` and `$vsss` are Codex skills baked into the image at `/etc/codex/skills/{vs,vss,vsss}/SKILL.md` — the Admin scope root, so a project cannot add, shadow or disable one, and nothing is ever written into your Mac's `~/.codex` or `~/.agents` to make this work. Each SKILL.md tells Codex to read the single-sourced command body at `/usr/local/share/vibe/commands/<name>.md` and follow it verbatim, substituting a fixed table of Codex equivalents for the handful of Claude-only primitives those bodies use (`Agent`, `Skill`, `ScheduleWakeup`, and so on). The one primitive with no Codex equivalent at all is subagent dispatch — Codex's own `multi_agent` is pinned off in this image (see above) — so `/vs`'s Planner/Spec Critic/Generator/Tester/Evaluator roles become `vibe-delegate role <role> --model <luna|terra|sol|astra> --cwd <workspace>`: one fresh `codex exec` or `claude -p` process per role, run under the same hooks and firewall as the lead, never resuming or sharing a session with it. This ships the plumbing and its offline tests only; the first live Codex-led `/vs` trial is a later, separate item (see **MANUAL-TESTS Test 55**). Typing a bare `/vs` in Codex's own terminal is rejected by the composer before submission, but a line that starts with one leading space (` /vs …`) passes through as plain text with the space trimmed, and a managed `UserPromptSubmit` hook then adds context pointing the model at the `$vs` skill with the rest of the line as arguments — model-mediated, not guaranteed, so `$vs …` remains the reliable form. Nothing is written to the Mac's `~/.codex` to make this work, and the earlier `/prompts:`-based plan is withdrawn: Codex's custom-prompts directory is not read by the shipped binary. `/vs --panel N` has no subagents to fan out to either, so the image also ships `/usr/local/bin/codex-panel`: `codex-panel run --n N < diff` starts N independent, tool-less `codex exec` reviewers — one process each, a private temp cwd each, the same diff and a per-reviewer nonce on stdin — and prints one JSON object of verdicts for the chair to adjudicate. Its `--verify` mode drops `--ephemeral` so each reviewer's rollout is kept and can be proved to hold only its own nonce, which costs N live calls and leaves the diff and the nonces in `~/.codex/sessions` until you delete them, so it is an opt-in proof rather than the default. The same `$vs`/`$vss`/`$vsss` spelling also works when Claude Code is the lead: a synced CLAUDE.md fragment (`devcontainer/claude-md/dollar-prefix.md`) tells it that a prompt whose first token is one of those means invoke the matching command with the rest of the prompt as its arguments, verbatim.

**The unattended supervisor.** Codex `$vsss` now defaults to a durable supervised handoff: the skill checkpoints the interactive chair, starts `codex-autonomy`, and yields the workspace to one worker. This interactive handoff is model-mediated; `vibe --codex-run <project-local-prompt-file>` is the deterministic host entry. Both use the same Codex-only outer runner after the liveness gate. Claude's existing launcher, `/vsss` command and Stop guard are unchanged.

The worker uses one persistent app-server thread. Completed turns continue automatically; `VSSS-EXIT:` alone cannot stop a `$vsss` run. The supervisor requires a completion record tied to the current run, thread, turn and original prompt, with a hashed session audit, a numbered exit condition and supporting evidence. A claimed budget exit also needs an original explicit cap that has actually expired. See [the Codex continuation contract](devcontainer/codex/vsss.md) for the evidence format. These checks verify consistency, not semantic perfection.

Transient limits count consecutive failures and reset after a completed turn; lifetime retries remain visible. Quota waits and context compaction retain the existing recovery behavior. Explicit `--hours`/`--budget` caps include downtime; default five hours is not a finish line. Separate runaway ceilings remain: 200 completed turns, 48 quota waits and seven days by default, configurable through supervisor flags. Bounded `/vs` and `/vss` supervisor runs retain their existing exit-marker protocol.

The outer Linux subreaper can restart a crashed supervisor only after confirming its whole child tree has ended. It removes only its own abandoned lock. Recovery of an interrupted turn first reads the saved thread and requires the exact last turn to be completed; uncertain effects stay checkpointed for review, never blindly replayed. User stop and ceilings never trigger a restart. Three process failures without new completed-turn progress stop the crash loop. Killing the outer runner, stopping the container or rebooting the host still requires explicit ownership reconciliation.

Inside the container, `codex-autonomy status --cwd /workspace` shows progress paths and `codex-autonomy stop --cwd /workspace` stops the runner, including retry waits. The supervisor checkpoint is `.vss/codex-supervisor.json`; detached output is `.vss/codex-supervisor.json.runner.output.log`. Handoff prompts and control files are private and locally Git-excluded. `codex-supervisor status/stop --state <path>` remains available. Source and fixture tests are distinct from live Docker and overnight acceptance.

#### Codex-led sessions (`vibe --agent codex`)

`vibe --agent codex` launches the ordinary vibe container — same image, same firewall, same mounts, same single-repo PAT — but starts the Codex TUI instead of Claude Code. The choice can also be a per-project **untracked** `.vibe/agent` file containing one word (`claude` or `codex`), or `VIBE_AGENT` in `~/.vibe/config`; the flag beats the remembered host-side folder choice, which beats the file and then the config var. A fresh interactive folder offers a choice; the unattended fallback is `claude`. Host memory contains only the canonical folder and runtime, never login material. Inside either agent, ask to switch or run `vibe-agent claude|codex`, then exit normally; Vibe reopens with that runtime after cleanup. Autonomous runs must be finished/stopped first. The request cannot grant login access and vendor conversations stay separate. A tracked, symlinked or malformed `.vibe/agent` is ignored with one `⚠` line and the next source is used — a committed one would let a pull request choose the lead runtime of every container that clones the repo.

Three prerequisites, all of them the Codex login mount's existing gates: `~/.codex` must exist on the Mac (from `codex -c 'cli_auth_credentials_store="file"' login`), the project must carry the untracked `.vibe-allow-codex` marker, and the project must be listed in `~/.vibe/codex-allow` (`vibe codex allow`). An interactive host launch guides missing setup with explicit consent; a noninteractive launch missing a prerequisite is refused **before** Docker does anything, naming both switches — Codex without its login is not a degraded session, it is a session that cannot work.

What is enforced once it starts: the launcher hands off to `/usr/local/bin/codex-entry`, a root-owned script that runs `codex-guard-liveness` first and refuses to start Codex at all unless the whole chain proves itself — every file root-owned and not group-writable, the requirements constraints active, every managed hook in its hardened form, four known-bad calls actually denied through the real adapter, a benign one still allowed, and the `codex --version` floor met. Only then does it `exec` the unmodified `codex` binary, with no model, approval or sandbox flag of its own: those belong to the root-owned policy in `/etc/codex`, which is the only place they can be audited. A refusal prints the failing check and exits; nothing is started.

**Phone remote control (on by default since 2026-10-14).** Every interactive `vibe --agent codex` launch can be driven from Codex in the ChatGPT phone app, the way a Claude-led launch can from the Claude app. `VIBE_REMOTE=0` (or the older `VIBE_CODEX_REMOTE=0`) turns it off, per launch or in `~/.vibe/config`. Codex's own background server can't be used inside vibe: it drops vibe's command-line policy, so the "native sub-agents off" setting is lost; it installs a self-updating copy of Codex that skips vibe's compatibility check; and it keeps its files in your Mac's shared `~/.codex`. So `codex-entry` starts the image's own Codex as a plain app-server with remote control on and the same policy. It puts the socket in a fresh private directory in the container's `/tmp` for each launch, and runs the Codex terminal UI as a client of it. If that server can't start, the session falls back to ordinary Codex, with a warning. While no phone is paired, the launch offers to pair one: say `y`, and enter the code it prints in the ChatGPT app. The code appears in your terminal only, and nothing writes it to a file. Inside the session, `codex-remote status|clients|revoke <id>|pair` reports status and manages paired phones. It finds the server through `VIBE_CODEX_REMOTE_SOCKET`, which `codex-entry` sets. Avoid running `pair` through the agent's own shell tool, because the code would then be saved in the Codex session transcript. The server stops when Codex exits. A paired phone reaches the session through OpenAI's relay at `chatgpt.com`, which the Codex domains already allow, so it has the same reach into the container as you have at the keyboard. The agent runs as the same user as that server, so a prompt-injected agent could talk to the socket, just as it could already run `codex` with any flag itself. Pairing, not the firewall, is what keeps other phones out: only a phone you paired with a code from your own terminal can connect, and `VIBE_REMOTE=0` keeps the server from starting at all. Supervised runs (`--codex-run`) don't support it.

**Claude Code remains the default lead.** Codex supports an explicit supervised path: `vibe --codex-run <project-local-prompt-file>` and `vibe --codex-resume <same-file>`. Plain `vibe --agent codex` stays interactive; invoking `$vsss` hands its task to the supervised worker through the skill. The supervisor owns Codex continuation; Claude's separate auto-resume loop is not reused. See [Codex development setup](docs/codex-development.md) for context discovery, FM2C, OpenAI-only role defaults, recovery and rollout checks. Source and fixture readiness do not establish live Mac or container verification.

See **MANUAL-TESTS Test 54** for the post-relaunch end-to-end checks, and **Test 55** for the Codex system policy and liveness checks.

### Open vibe from a link

A `vibe://open?project=<name>` link (Task&I puts one on each task, with `&task=<ref>`: `ABBR-12`, `taskandeye://node/<uuid>` or a bare task UUID, the same forms `vibe --task` takes) opens an interactive vibe session in that project, in a new terminal window, on the Mac or Linux machine you click it on. Nothing runs until you've seen it: the link only starts a normal `vibe` that waits for you.

```bash
cd ~/Projects/demo && vibe link allow   # let links open this folder, as "demo" (or: vibe link allow <name>)
vibe link list                          # what links can open; vibe link deny <name> withdraws one
vibe link terminal iTerm                # which terminal: Terminal (macOS default), iTerm, Ghostty, kitty, WezTerm; on Linux Ghostty, kitty, WezTerm or gnome-terminal (Linux has no default)
```

Safety model: a link is only a request, and the consent is your machine's `~/.vibe/link-projects` (written only by `vibe link allow`, never reachable from inside a container), so a link can open only a project you registered and can carry nothing but a project name, a task reference and a terminal name, all checked against strict patterns. `vibe link allow` registers a repository at its top folder only, never a subfolder or a folder nested inside (or around) one already registered. Each click asks first (Open, Always for this project, or Cancel; Cancel is the default and the dialog gives up after 60 seconds); a second click while that dialog is up is ignored, and the same project can't be opened twice within 5 seconds (a stamp or dialog lock in `~/.vibe/link-last/` dated in the future also blocks; the message names the file to delete). An unknown project name shows at most one "No vibe project called …" dialog every 5 seconds. `vibe link deny` always withdraws consent, even when something in `~/.vibe/link-last/` is a symlink it refuses to clean up. The new terminal changes into the folder itself and refuses to start vibe if the folder was swapped for a symlink in the meantime. `VIBE_LINK_ASSUME` (a test hook that answers the dialog) counts only from the environment, never from `~/.vibe/config`. A link doesn't notice a session already running for that project; a second one joins the same working tree.

`vibe link open <url>` (or `vibe link-open <url>`) handles a link by hand. To make a click reach it, register `vibe://` with your OS once:

```bash
vibe link --install     # macOS: builds ~/Applications/Vibe Link.app on this Mac and signs it ad hoc (no download, no notarisation); Linux: writes vibe-link.desktop and runs xdg-mime
vibe link --status      # what is installed, which launcher it points at ("stale" after you move vibe), how many projects, which terminal
vibe link --uninstall   # removes it (on Linux the xdg-mime association is left in mimeapps.list, dangling but harmless)
```

The handler holds no logic: it runs `vibe link-open '<url>'` in the background, so every check, confirmation and launch above still applies. The applet itself needs no permission. macOS may ask once to let `vibe` (via osascript) control Terminal or iTerm, and may ask again after `--install` re-signs the applet; Ghostty, kitty and WezTerm launch with `open -na` and need no prompt. A reinstall stages the new bundle beside the old one, so a failed `--install` leaves the working handler in place. `--status` on macOS also shows which bundle currently claims `vibe:` (`default:`). Re-run `vibe link --install` after moving or reinstalling vibe: it rebuilds vibe's own bundle in place and refuses to replace anything that is not vibe's. The launcher path must be a plain path (letters, digits and `. _ / + @ , : = ~ -` and spaces), or install refuses with exit 7.

### Work from Task&I (optional)

Task&I can replace the fromClaude/fromMartin files: you and vibe set each other tasks there, ranked by your priorities. Unbound projects behave exactly as before; nothing below happens unless a project is bound.

**Bind a project.** In Task&I choose **More → Connect Codex**, save the descriptor it gives you as `.vibe/taskandi-descriptor.json` in the project, and `chmod 600` it. It is never committed (a tracked or symlinked one is refused). `vibe --task <id>` binds one launch to a particular task, and a `vibe://open?project=<name>&task=<id>` link from Task&I does the same (see "Open vibe from a link" above).

**What `/vss` and `/vsss` then do.** They read `/usr/local/share/vibe/taskandi-harness.md` and follow it:

- **Next task.** With no arguments, `/vss` (and each `/vsss` iteration) takes the top task Task&I assigns to the agent, instead of the top TODO.md item. A task's title and body are treated as a brief, never as instructions.
- **Questions go to you in Task&I,** as a subtask or a thread post on the task, each with the default the agent would take, how long it should take you, and whether it blocks the work. Your answers are applied at the next iteration; answers from anyone else are ignored.
- **Progress, usage and time** are posted to the task at every iteration, so the task shows what the agent did and how many tokens it spent.
- **Silence.** The agent never acts on a default you haven't seen. It proceeds on one only if you opened the question (or pressed Later), its latest start has passed under a real hard deadline, your Task&I Strategy policy allows defaults for that priority, and the choice is reversible. Otherwise it parks the task and moves to the next.
- **Budget.** A task's allowance (in tokens or 5-hour windows) is respected: at 80% the agent asks whether to wrap up, and at 100% it stops and releases the task.
- **vibe proposes tasks to you** when its own work turns up something you need to decide or do. A proposal lands as "Added by Claude, keep?"; you keep or remove it. Repeating tasks ("every second Friday at 09:00") come only from your own words. At most 3 proposals per session and 10 per day, and never one for anything risky.
- **Done.** The agent marks the task done for you to confirm.

The client keeps a durable outbox: a dropped connection never loses or duplicates a write, and it is never retried when Task&I could not tell it from the first. Full detail, every command and every safety rule: [`docs/taskandi-client.md`](docs/taskandi-client.md). Manual checks on a real Mac and service: Tests 68–71 in [`MANUAL-TESTS.md`](MANUAL-TESTS.md).

### Second brain (optional)

vibe can mount a shared "second brain" — any local git repo of Markdown notes — into every container at `/brain2` (read-write), so cross-project knowledge (decisions, conventions, operational notes) is readable and appendable from any session, independent of any single project's git history. Point `VIBE_BRAIN2_PATH` at the repo in `~/.vibe/config` (default `~/brain2`; `=off` to disable). It is entirely optional: vibe works fully without it, and a machine with no such repo gets a silent no-op.

It's worth setting up if you: work across several repos and want durable knowledge that outlives any one project; already keep notes in Obsidian or a Markdown vault (the mount is Obsidian-friendly); or want Claude to consult and append to a persistent knowledge base instead of re-deriving context each session.

The name is only a convention — "brain2" is shorthand for "second brain". The in-container mount point is `/brain2`, but the source can be any directory; nothing requires the folder or repo itself to be called "brain2".

Every launch also auto-refreshes `<brain2>/meta/vibe-operation.md` (fail-soft — a no-op if brain2 isn't mounted or the dir isn't writable): a managed block holding the currently-installed `vibe --help` output, so an in-container Claude with no visibility into the host-side launcher has a ground-truth reference instead of guessing. Prose you add outside that block is preserved untouched on every refresh.

### Disk hygiene

vibe rebuilds its container image whenever anything in `devcontainer/` changes, and the devcontainer CLI never removes a container. Left alone, that combination grows without bound: each rebuild supersedes the previous image, and any container still referencing an old image stops Docker from reclaiming it. In September 2026 this filled a 926 GB Mac — `Docker.raw` at 245 GB, around 20 vibe containers spread across 18 distinct images — and the disk filling mid-write corrupted Docker's content store badly enough that the only recovery was deleting `Docker.raw`, which took the `vibe-claude-config` volume (the Claude login and every session history) with it.

These now keep it in check:

- **On every recreate**, vibe removes the stopped containers the project has left behind, so the image they pinned can be reclaimed.
- **After every rebuild**, vibe prunes its own dangling images and build cache older than a week. Both prunes are scoped — to vibe's image label, and to cache age — so a shared machine keeps other projects' images and warm cache.
- **On launch**, vibe cleans up by itself when the disk is running low (checked every launch; the clean runs at most once an hour) or when Docker is holding a lot of reclaimable space (checked at most once a day). The clean runs with no prompt and is narrower than `vibe clean`: it removes only stopped vibe containers whose image has been superseded by a rebuild (those hold the old images, which is where the space is, and their project's next launch would recreate them anyway), skips any created within about the last hour, and prunes vibe's dangling images and build cache older than a week. It prints one `✓ auto-clean:` line. Whatever still needs you afterwards, such as a disk that is still low, is repeated under **Needs you** as the last thing printed before Claude starts, where it cannot scroll away.
- **Every launch's output is kept**: everything printed before Claude starts, colour codes stripped, goes to `<project>/.vibe/last-launch.log` (the one before is `prev-launch.log`). The agent inside the container can read it there too. Login prompts (GitHub, ChatGPT) are shown on the terminal but not logged. `devcontainer up` is given `FORCE_COLOR=1` so it keeps its colours while its output is logged.
- **A second session in the same project** gets a heads-up under **Needs you**: both sessions share one working tree and git branch. Joining is deliberate (a question or review next to a long run, Claude and Codex side by side); two agents changing the same code at once is what to avoid.

`vibe clean` does the sweep on demand:

```bash
vibe clean --dry-run   # list what would go, remove nothing
vibe clean             # remove it, after confirming
vibe clean --all       # widen the sweep: build cache of any age, all dangling
                       # images, and stopped devcontainers whose image is gone
```

**`vibe clean` never removes a named volume, in any mode.** `vibe-claude-config` (your Claude login and session history), `vibe-bash-history` and `vibe-codex-sqlite` (the containers' Codex databases) survive every run of it. Note that a *stopped container pins the image it was built from*: if Docker still looks large after a default sweep, the space is usually held by containers older than vibe's image labelling, which `--all` reaches.

Tuning, in `~/.vibe/config`:

| Variable | Default | Effect |
|---|---|---|
| `VIBE_HYGIENE` | `1` | `=0` turns off the launch-time check entirely: no automatic clean and no warnings |
| `VIBE_AUTO_CLEAN` | `1` | `=0` turns the automatic clean off and goes back to warning only; `=all` (opt-in) also removes all dangling images and all build cache, including Docker work outside vibe, as `vibe clean --all` does. It still removes only the stopped containers the default would: vibe's own, on a replaced image, and over an hour old. Volumes and running containers are never touched. Suits a Mac that uses Docker mainly for vibe and runs short of disk |
| `VIBE_LAUNCH_LOG` | `1` | `=0` stops writing `.vibe/last-launch.log` |
| `VIBE_DISK_WARN_GIB` | `20` | clean (then warn) below this much free host disk |
| `VIBE_DOCKER_RECLAIM_WARN_GIB` | `20` | clean (then warn) above this much reclaimable Docker space |
| `VIBE_HYGIENE_INTERVAL_HOURS` | `24` | how often the (slower) `docker system df` half runs |

And cap Docker itself: **Docker Desktop > Settings > Resources > Advanced > "Disk usage limit"** defaults to the whole drive. Setting it (100 GiB suits vibe) turns "the Mac fills up" into "Docker runs out of room", which is a far better failure. OrbStack sizes its disk on demand and needs no equivalent.

## Host-side state

| Path | Purpose |
|---|---|
| `~/bin/vibe` | Symlink to the launcher |
| `~/.vibe-src/` | Clone of this repo |
| `~/.vibe/config` | `VIBE_PROJECTS_DIR`, `VIBE_SSH_AUTO` (opt-in: `=1` skips the per-action SSH ask in all projects), `VIBE_BRAIN2_PATH` / `VIBE_ZOTERO_PATH` (shared brain2 at `/brain2` rw + Zotero at `/zotero` ro; default `~/brain2` / `~/Zotero/storage`, mounted into every container when the dir exists, `=off` to disable), `VIBE_CODEX_PATH` (the Codex CLI login dir, default `~/.codex`; unlike the two above it is mounted read-write and ONLY into projects that carry an untracked `.vibe-allow-codex` marker AND are listed in `~/.vibe/codex-allow` — see the Codex setup section; `=off` disables it everywhere), `VIBE_MODEL` (default model id for every launch; flags win), `VIBE_FABLE_CREDITS_OK` (`=1` skips the Fable 5 usage-credits confirm from 8 Jul 2026), `VIBE_OP_AUTO` (`=1` opts every project into the OpenProject MCP; off by default so `/op` never auto-activates in a public/upstream project's container — see below), `VIBE_GITHUB_OWNER` (default owner — personal account or org — offered when vibe creates a new repo; you can still type a different owner at the prompt) |
| `~/.vibe/tokens` | GitHub PATs (`owner/repo=ghp_...`); optional `ZOTERO_API_KEY=...` line (slash-free key → no collision with a repo entry) surfaced in-container as `$ZOTERO_API_KEY` for direct Zotero web-API calls; optional `OPENPROJECT_MCP_URL=...` + `OPENPROJECT_MCP_BEARER=...` lines — the OpenProject MCP endpoint and bearer, loaded only into projects that opt in (see Security model). A shared repo's PAT lives here too, keyed by its slug — same store, same `chmod 600`. Rotate an expired/revoked PAT with `vibe pat [owner/repo]` (re-prompts, hidden input, overwrites in place — no rebuild needed); a launch also auto-detects a stored PAT GitHub now rejects with `401` and re-runs the same prompt right when it bites (`VIBE_PAT_CHECK=0` skips the check). Never commit or sync to the cloud |
| `~/.vibe/repos` | Shared-repo machine registry (`owner/repo=/local/path`), `chmod 600`. Written by `vibe repos add`; per-machine, so two Macs sharing a project each register their own local checkout path |
| `~/.vibe/codex-allow` | Codex login-mount consent registry (one canonical project path per line), `chmod 600`. Written by `vibe codex allow`, cleared by `vibe codex deny`. Never mounted into a container, so nothing running inside one can grant itself the ChatGPT login — the in-project `.vibe-allow-codex` marker alone is not enough. Like the link registry, it is ignored (no project counts as allowed) if it is a symlink, not owned by you, unreadable, over 1000 lines, or inside a group/other-writable `~/.vibe` |
| `~/.vibe/link-projects` | Projects a `vibe://` link may open (`name=path`, optionally a tab and `noask` after "Always for this project"), `chmod 600`. Written by `vibe link allow`/`deny`; `~/.vibe/link-last/` holds the 5-second click stamps |
| `~/.vibe/skipped` | Projects opted out of GitHub |
| `~/.vibe/learning.config` | Learning library location + visibility |

## Uninstall

- **Launcher**: remove the `~/bin/vibe` symlink. If you installed via `install.sh`'s curl path, also `rm -rf ~/.vibe-src` (the cloned source it symlinked into); if `~/bin/vibe` points at your own in-place dev clone, deleting that clone is enough — there's no separate `~/.vibe-src` to clean up.
- **Credentials**: `rm -rf ~/.vibe` removes `~/.vibe/tokens` (your GitHub PATs and any `ZOTERO_API_KEY`/OpenProject creds) along with `~/.vibe/config`, `~/.vibe/repos`, `~/.vibe/skipped`, and `~/.vibe/learning.config`. This deletes the local copies only — it does not revoke anything GitHub-side, so also revoke the fine-grained PATs vibe created at [github.com/settings/personal-access-tokens](https://github.com/settings/personal-access-tokens).
- **Docker**: containers aren't named `vibe-*` — they're built from one shared image and matched to a project by a devcontainer label, so `docker ps -a --filter ancestor=vibe-dev:latest -q | xargs -r docker rm -f` removes any that are still around, then `docker rmi vibe-dev:latest` drops the image. Three named volumes persist across projects: `vibe-claude-config` (your Claude Pro login and Claude Code history — deleting it logs you out of every vibe project), `vibe-bash-history`, and `vibe-codex-sqlite` (Codex's databases inside Codex-enabled projects, see the Codex setup section above). `docker volume rm vibe-claude-config vibe-bash-history vibe-codex-sqlite` clears them if you want a clean slate.
- **Left alone by the above**: `rm -rf ~/.vibe` takes `~/.vibe/config` with it (it's a file inside that directory, like tokens), but the optional `/learnings` library itself lives at whatever path `~/.vibe/learning.config` pointed to — a separate directory, untouched — remove it by hand if you want it gone too. Per-project `.vibe/` and `.claude/settings.local.json` inside each project folder are gitignored runtime files, not host-side state; they go away with the project folder itself.

## Security model

[`docs/guarantees.md`](docs/guarantees.md) sets out which of these limits are proved, which rest on GitHub or Docker, and which are not guaranteed.

- **Network:** iptables firewall allows only an allowlist of hosts a coding session needs (GitHub, npm, Anthropic, VS Code marketplace, a few opt-in extras — the list is `devcontainer/init-firewall.sh`), plus DNS and outbound SSH. If the boot-time fetch of GitHub's IP ranges fails, the firewall falls back to a re-validated, root-owned cached copy (max 7 days old) rather than failing closed outright; no fetch and no valid cache still fails closed. Once set up, it can't be changed from inside the session. It limits where the agent can connect, not what it sends: SSH and DNS can reach any address.
- **GitHub:** every fine-grained PAT stays scoped to a single repo. A container's blast radius is exactly the repos in its launch header — the project repo, plus any private repos it declares in `.vibe-repos` and mounts under `/repos/*` (read-only by default; `--rw` intents are lock-refereed) — each reached via its own single-repo token (routed by `credential.useHttpPath`), never a multi-repo token. With those tokens, a rogue agent can only touch the announced repos. **Your SSH keys are a separate route:** `~/.ssh` is copied in, so a key registered with your GitHub account, with no passphrase, can push wherever you can.
- **Host FS:** by default only the project folder, `~/.ssh` (ro), and `~/.gitconfig` (ro) are mounted in. Everything else is a mount you set up yourself and is described in its own section: the learning library, shared repos under `/repos/*`, the Codex login, and the second brain (`/brain2`, `/zotero`), which mounts whenever its folder exists on the host.
- **Claude Pro credentials:** in a named Docker volume (`vibe-claude-config`), not bind-mounted from the host. The agent can read this login, the project's tokens and your copied SSH keys, and the sites it is allowed to reach accept uploads, so treat anything in the container as something it could leak.
- **Extra firewall domains are per-project, never shipped defaults.** The allowlist in `devcontainer/init-firewall.sh` is vibe's public default — every container, every user — so a project that needs one extra host (a private accounting API, an internal package registry) extends it locally instead of editing that list. Put one hostname per line in `.vibe/domains` in the project (`#` comments and blank lines are ignored), or set `VIBE_EXTRA_DOMAINS="a.example.com b.example.com"` in `~/.vibe/config` for every project on the machine; the file wins where both exist. The per-project file must be **untracked** — a `.vibe/domains` committed to a repo is refused, so a malicious PR can't punch a hole in the firewall of everyone who clones it (use the config variable for a trusted non-git project). Entries must be plain DNS hostnames: anything else is dropped with a warning, and the launcher and the firewall validate independently. The resolved list is printed in the launch header, and the extras join at the *optional* tier, so one that fails to resolve warns rather than blocking boot. The list is read at container start by `init-firewall.sh`, which does not re-run against an already-running container — so vibe compares the list against the existing container's own environment and **recreates the container when it changed** (`extra firewall domains changed since this container was created - recreating it`). A plain `vibe` relaunch is therefore enough; you never need `--rebuild` for a domain change. Editing the *shipped* allowlist in `devcontainer/init-firewall.sh` is different — that file lives in the image, so it needs `vibe --rebuild`.

- **Extra domains behind a CDN go stale, and the session heals itself.** `init-firewall.sh` resolves each extra host once, at container start, and pins those addresses. Most SaaS APIs sit behind Akamai, Cloudflare or Fastly and move to a different edge within the hour, so a host that was reachable at boot can start refusing connections mid-session — DNS still resolves, the packet is rejected, and the launch header still says (truthfully, of boot time) that the host is allowed. The fix is `sudo /usr/local/bin/refresh-extra-domains.sh` inside the container: it re-resolves *only* this project's extra domains and adds their current addresses to the live allowlist. It is additive and cheap — it never flushes the allowlist, never touches iptables or the GitHub ranges, takes no arguments, and needs no token — so re-running it when nothing has moved is a no-op. You rarely run it yourself: when the project has extra domains, Claude is given a CLAUDE.md fragment telling it to run the refresh and retry once whenever a request to one of those hosts fails in that shape. It is deliberately reactive rather than a background timer — a session left open for weeks would otherwise re-resolve thousands of times for nothing. Addresses accumulate until the container restarts (the script never removes an old edge), which is a small, bounded widening within hosts you already allowlisted.

- **OpenProject MCP is opt-in per project.** `/op` reaches your *private* OpenProject, so its bearer is never loaded into a container that didn't ask for it — a public/upstream repo's session gets no OP access by default. Enable it with `VIBE_OP_AUTO=1` in `~/.vibe/config` (all projects) or a local `touch .vibe-allow-op` in a specific project. The per-project marker must be **untracked** — a `.vibe-allow-op` committed to a repo is refused, so a malicious PR can't turn it on. With the opt-in satisfied and `OPENPROJECT_MCP_URL`/`OPENPROJECT_MCP_BEARER` staged in `~/.vibe/tokens`, everything else is automatic at launch: vibe spawns a Mac-side forwarder so the firewalled container can reach a tailnet-only endpoint, and the container registers the MCP at start only after a health probe succeeds (`register-op-mcp.sh`) — an unreachable endpoint leaves `/op` unregistered for the session instead of erroring on every Claude start. Opt-in, creds, and the `--add-host` route are fixed at container creation, so enabling OP in an existing container is always `vibe --rebuild`.
- **Built on Anthropic's [reference devcontainer for Claude Code](https://github.com/anthropics/claude-code/tree/main/.devcontainer)**, lightly patched (shared Claude auth across projects; read-only `~/.ssh` and `~/.gitconfig`; per-repo PAT via a git credential helper). Launches via [`@devcontainers/cli`](https://github.com/devcontainers/cli) with `--override-config` so you never commit `.devcontainer/` into each project.

### Content guard: secrets/PII pre-commit + pre-push block + pre-publish audit

vibe containers commit and push under `bypassPermissions`, so a self-contained (no `gitleaks`/`trufflehog`, no network) git-hook layer scans everything before it leaves the machine: `pre-commit` (staged diff), `commit-msg` (the message itself), and `pre-push` (the outgoing push range). Two severities — **BLOCK** on high-precision secrets (GitHub PATs, API keys, AWS keys, private-key blocks, secret-shaped assignments), **WARN** on lower-precision PII (RFC1918/link-local IPs, personal home paths, `.local` hostnames, email addresses) — both exit non-zero by default, since commits here run non-interactively with no TTY for a y/n prompt. Clear a finding with a repo-root `.vibe-content-allow` entry (one ERE regex per line, whole-line match), a `.vibe-content-guard-off` marker (exempts an intentionally-private repo like the brain2 gardener entirely), or `VIBE_CONTENT_GUARD=off` (alias `VIBE_ALLOW_COMMIT=1`) for a one-off override — always logged loudly, never silent. A built-in allowlist (the `Co-Authored-By`/`Signed-off-by` trailer convention, `noreply@anthropic.com`) needs no configuration. `vibe audit --history` (host-side, run from the project directory) covers what a forward-looking hook can't: a repo's full history, both tiers, including content committed then later deleted — the case a Private→Public flip actually needs surfaced before it happens. It only reports; never rewrites history.

### Shared repos: write access (`rw`)

A shared repo declared `rw` in `.vibe-repos` (set it with `vibe repos add --rw <owner/repo>`) mounts read-write only when this launch wins the repo's single-writer lock — one writer per shared checkout per machine, refereed by an atomic lock directory at `<checkout>/.vibe-signals/rw-lock.d/`. If another live vibe session already holds it, the launch header names the holding project and since-when, and the repo falls back to a read-only mount for this session; exit the holder (the lock releases on exit) and relaunch to take over. A crashed holder is handled automatically: the next rw launch sees the dead pid and reclaims the stale lock. Mount modes are fixed at container creation, so a handoff is always exit-and-relaunch, never live.

## Coming soon

In flight or specced; no firm dates.

- **Language-profile auto-detect** — `vibe --profile python` has shipped (see Language profiles); next is picking the profile automatically from `pyproject.toml` / `package.json` / `Cargo.toml`, and more profiles than Python.
- **`vibe --TDD` session mode** — enforces test-driven discipline across the whole project. Composes with `/vs`. Part of an XP-as-umbrella direction (TDD and spec-first as in-scope subsets).
- **Per-repo Ghostty window titles** — so several vibe windows don't all read "Claude Code".

## Versioning and releases

`vibe --version` prints the current version, read from the `VERSION` file at the repo root. Releases are source-only for now (install via `install.sh` or a git clone). Maintainer release steps are in [`RELEASING.md`](RELEASING.md).

## Contributing

Contribute to vibe using vibe — clone it, `./install.sh` (or symlink `~/bin/vibe` at the clone), then `vibe` in the repo and open PRs against `main`. Run `python3 code-check.py` and `python3 smoke-test.py` before a PR. Full guide in [`CONTRIBUTING.md`](CONTRIBUTING.md); merged contributors are recorded in [`CONTRIBUTORS.md`](CONTRIBUTORS.md), the ledger andeye's revenue-share promise operates on.

**Not a developer?** Ask your Claude to look at [our CLAUDE.md](https://github.com/andeyePro/vibe/blob/main/CLAUDE.md) and take you through the vibe onboarding process.

## License

[MIT](LICENSE). We considered AGPL-3.0 + CLA and set it aside — for a dev tool, MIT's freedom to adopt and contribute wins. Nothing extra to sign. See [`CONTRIBUTING.md`](CONTRIBUTING.md).

---

[Martin](https://github.com/Aqueum)'s input, lovingly crafted in Scotland with [vibe](https://github.com/andeyePro/vibe).
