# What vibe guarantees, and what it doesn't

vibe runs an agent with no approval prompts, so it matters which of its limits
hold against an agent that is actively trying, and which only catch mistakes.
This page sorts them. Each is one of:

- **Proved**: stated as a small model and checked against the real script, over
  every combination of a small state space plus random and hostile input
  (`smoke/checks_66_guard_model.py`). That is strong testing, not a
  mathematical proof of shell code.
- **Held elsewhere**: true, but something other than vibe enforces it.
- **Not guaranteed**: don't rely on it. What would make it hold is listed.

## In short

| Promise | Verdict |
|---|---|
| The agent can't read a credential it wasn't given | **Held elsewhere** (Docker), but it is given more than the repo token |
| The agent can't push outside its own repository | **Held elsewhere** for the token (GitHub). **Not guaranteed** if your SSH keys can push to GitHub |
| The agent can't reach a site off the list | **Proved** for direct connections made by one start of the container. **Not guaranteed** against deliberate tunnelling |
| The agent can't turn the guards off | **Proved** for the running firewall. **Not guaranteed** for the command hooks |

## 1. Credentials

**Proved.** The git credential helper never hands the project's token to a
request that names another repository, and gives each shared repository only its
own token.

**Held elsewhere.** Other projects' GitHub tokens stay in `~/.vibe/tokens` on
the host, which is not mounted. Docker's isolation keeps them there.

**What the agent can read, by design.** Assume anything in this list can be
read, and copied somewhere the container can reach:

- the project's GitHub token, and any shared repositories' tokens. The helper
  decides what git is given; it does not hide the tokens, which are in the
  session's environment.
- any other key you configured for the container, such as Zotero or Gemini
- your Claude login, and your Codex login if you allowed it for the project
- **the files at the top level of your `~/.ssh`**, copied so that SSH to your
  machines works

**Not guaranteed: that SSH keys stay within the project.** A key with no
passphrase works from the container wherever it works from your Mac. If one of
them opens your own account on the host, everything in that account is in reach,
`~/.vibe/tokens` included.

*What would make it hold:* a separate, limited SSH key per project instead of a
copy of `~/.ssh`. Until then, protect keys the agent doesn't need with a
passphrase, or keep them outside the top level of `~/.ssh`.

## 2. Pushing to other repositories

**Held elsewhere.** A fine-grained token limited to one repository is refused by
GitHub for every other. vibe asks for that kind of token, but can't stop you
pasting a broader one.

**Not guaranteed over SSH.** The token's limit does not apply to SSH. If a key
in `~/.ssh` is registered with your GitHub account, it can push wherever you
can. A passphrase, or a hardware key that needs a touch, prevents that.

*What would make it hold:* the per-project SSH key above, or not copying keys
that are registered with GitHub.

**Force-pushing and deleting branches.** The command guard blocks the usual
spellings of a forced, deleting or mirroring `git push`, and lets ordinary
pushes through. It reads the text of the command, so it catches mistakes, not
intent: an alias or a script file gets past it. **Branch protection on GitHub is
what makes a branch unforceable.** Turn it on for branches you care about.

## 3. Reaching other sites

**Proved.** After a normal start, the firewall allows new outbound connections
to these and nothing else: GitHub's published ranges, the listed domains, the
project's extra domains, the container's local Docker network and the host, plus
SSH (port 22) and DNS (port 53) to any address. If any step of the build fails,
the result is closed.

**Not guaranteed: that data can't leave.** The firewall limits where an agent
can connect, not what it sends:

- **SSH and DNS go to any address.** Either can carry other traffic to a machine
  someone has prepared for it.
- **Allowed sites accept uploads.** GitHub alone is enough to publish a file.
- **Shared addresses.** The firewall matches IP addresses, and big hosting
  networks serve many sites from one address, so allowing a site can allow its
  neighbours.
- **The host and local Docker network are open**, including services listening
  there.
- **IPv6 is not filtered.** Docker gives containers no IPv6 route by default. If
  you have turned IPv6 on for Docker's default network, the list doesn't apply
  to it.

*What would make it hold:* a proxy outside the container that checks site names,
SSH limited to named hosts, DNS limited to Docker's own resolver, and an IPv6
rule set that refuses everything.

**Not guaranteed: the list for the next start.** `.vibe/domains` is in the
project folder, so the agent can edit it, and vibe reads it at the next launch.
vibe refuses the file if it is committed, and prints the extra domains in the
launch header: read that line. *What would make it hold:* keeping the approved
list on the host and asking there when a project wants more, as `vibe codex
allow` does.

## 4. Turning the guards off

**Proved: the running firewall.** Setting it up needs root, which the session has
only through three fixed commands. Once a container's firewall has been set up,
or has failed closed, running the set-up again from the session changes nothing,
whatever it is given. Two runs at once can't both build it. The refresh command
takes no arguments and only re-adds the project's own domains.

**Assumed, not proved:** that `sudo`, the kernel's packet filter and Docker do
their jobs, and that the firewall script starts at all. If it can't be run, the
container start does not currently stop. One of the three root commands starts
the network name service (`avahi-daemon`) and accepts any arguments; no way to
misuse it is known, but it is wider than it needs to be.

**Not guaranteed: the command hooks.** For Claude Code sessions, the hooks that
run the file and command guards are registered in settings files the agent can
write. vibe rewrites the project's file at every launch, but nothing stops a
session changing it, or your user settings, in between. The file guard is
reliable about which path a tool call really means (that part is **proved**). It
only sees Claude Code's own file tools, and the command guard only reads command
text. Treat both as seat belts.

*What could make it hold (a proposal, not built or tested):* registering the
hooks in a root-owned, system-wide settings file baked into the image. The files
they protect would still need read-only mounts, or no mount, to be safe from an
ordinary script. Codex-led sessions already use a root-owned policy.

## What this means in practice

- Give each project a token for one repository, and set its expiry.
- Turn on branch protection for branches that matter.
- Put passphrases on SSH keys the agent has no business using.
- Read the launch header: it lists the repositories and extra domains in reach.
- Don't open a project whose contents you distrust with secrets you couldn't
  replace.

Found a way round something marked **Proved**? Please report it privately:
[SECURITY.md](../SECURITY.md).
