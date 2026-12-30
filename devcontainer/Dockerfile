# Vendored from anthropics/claude-code .devcontainer/Dockerfile
# Upstream commit: 0385848b4e737831fc3b973d9a78d31950a87d9d
# Fetched: 2026-04-18. Re-checked 2026-09-25 against upstream main: Dockerfile
# and devcontainer.json unchanged; init-firewall.sh only dropped
# statsig.anthropic.com, which vibe had already removed.
# To resync: re-fetch from
#   https://raw.githubusercontent.com/anthropics/claude-code/<sha>/.devcontainer/Dockerfile
# then re-apply the vibe-specific patches (openssh-client, shellcheck,
# credential-helper, agents/, commands/).

FROM node:22

ARG TZ
ENV TZ="$TZ"

ARG CLAUDE_CODE_VERSION=latest
# The fallback / floor-verified Codex. The launcher normally passes the latest
# release instead (and falls back to the last version that passed
# codex-compat-check); this default is used when it can't reach npm.
ARG CODEX_VERSION=0.156.1

# Install basic development tools and iptables/ipset
RUN apt-get update && apt-get install -y --no-install-recommends \
  less \
  git \
  procps \
  python3 \
  sudo \
  fzf \
  zsh \
  man-db \
  unzip \
  gnupg2 \
  gh \
  iptables \
  ipset \
  iproute2 \
  dnsutils \
  aggregate \
  jq \
  nano \
  openssh-client \
  vim \
  avahi-daemon \
  avahi-utils \
  libnss-mdns \
  shellcheck \
  && apt-get clean && rm -rf /var/lib/apt/lists/*

# Enable mDNS (.local resolution) — insert mdns4_minimal before dns.
# Idempotent: a plain `s/…dns/…mdns4_minimal … dns/` re-applies on every build
# layer that re-runs it and on any image whose base already carries the entry,
# leaving `mdns4_minimal [NOTFOUND=return]` duplicated in the hosts: line
# (observed live 2026-09-02). The negative lookahead-equivalent — skip the
# substitution when the line already mentions mdns4_minimal — makes a
# twice-applied edit yield exactly one entry. NOTE: existing images already
# carry the duplicate; the fix only lands on a cache-busted `vibe --rebuild`.
RUN sed -i '/^hosts:/{/mdns4_minimal/!s/\(hosts:.*\)dns/\1mdns4_minimal [NOTFOUND=return] dns/}' /etc/nsswitch.conf

# Permit package installation during the image build only.
RUN mkdir -p /usr/local/share/npm-global && \
  chown -R node:node /usr/local/share/npm-global

ARG USERNAME=node

# Persist bash history.
RUN SNIPPET="export PROMPT_COMMAND='history -a' && export HISTFILE=/commandhistory/.bash_history" \
  && mkdir /commandhistory \
  && touch /commandhistory/.bash_history \
  && chown -R $USERNAME /commandhistory

# Set `DEVCONTAINER` environment variable to help with orientation
ENV DEVCONTAINER=true

# UTF-8 locale so terminal UIs (Claude Code spinner glyphs, box-drawing) render
# correctly. node:22 inherits glibc's `C` default, which strips non-ASCII.
# C.UTF-8 is provided by glibc — no locale-gen required.
ENV LANG=C.UTF-8
ENV LC_ALL=C.UTF-8

# Create workspace and config directories and set permissions
# /home/node/.codex-sqlite is the mount point of the vibe-codex-sqlite volume
# (Codex's databases, pinned by /etc/codex/requirements.toml sqlite_home).
# Created node-owned here so a fresh named volume inherits that ownership.
RUN mkdir -p /workspace /home/node/.claude /home/node/.codex-sqlite && \
  chown -R node:node /workspace /home/node/.claude /home/node/.codex-sqlite

WORKDIR /workspace

ARG GIT_DELTA_VERSION=0.18.2
RUN ARCH=$(dpkg --print-architecture) && \
  wget "https://github.com/dandavison/delta/releases/download/${GIT_DELTA_VERSION}/git-delta_${GIT_DELTA_VERSION}_${ARCH}.deb" && \
  sudo dpkg -i "git-delta_${GIT_DELTA_VERSION}_${ARCH}.deb" && \
  rm "git-delta_${GIT_DELTA_VERSION}_${ARCH}.deb"

# Set up non-root user
USER node

# Install global packages
ENV NPM_CONFIG_PREFIX=/usr/local/share/npm-global
ENV PATH=$PATH:/usr/local/share/npm-global/bin

# Set the default shell to zsh rather than sh
ENV SHELL=/bin/zsh

# Set the default editor and visual
ENV EDITOR=nano
ENV VISUAL=nano

# Default powerline10k theme
ARG ZSH_IN_DOCKER_VERSION=1.2.0
RUN sh -c "$(wget -O- https://github.com/deluan/zsh-in-docker/releases/download/v${ZSH_IN_DOCKER_VERSION}/zsh-in-docker.sh)" -- \
  -p git \
  -p fzf \
  -a "source /usr/share/doc/fzf/examples/key-bindings.zsh" \
  -a "source /usr/share/doc/fzf/examples/completion.zsh" \
  -a "export PROMPT_COMMAND='history -a' && export HISTFILE=/commandhistory/.bash_history" \
  -x

# zsh-in-docker hardcodes en_US.UTF-8 at the top of .zshrc, which isn't
# generated in this image and clobbers the C.UTF-8 ENV above. Rewrite it so
# zsh sessions inherit the same locale as everything else.
RUN sed -i 's/en_US\.UTF-8/C.UTF-8/g; s/en_US:en/C/g' /home/node/.zshrc

# Install the vendors' unmodified CLIs; Codex uses the host's subscription login.
RUN npm install -g @anthropic-ai/claude-code@${CLAUDE_CODE_VERSION}
RUN npm install -g @openai/codex@${CODEX_VERSION}


# Copy and set up firewall script, SSH setup, env hint, and credential helper
COPY init-firewall.sh /usr/local/bin/
COPY refresh-extra-domains.sh /usr/local/bin/
COPY setup-ssh.sh /usr/local/bin/
COPY setup-git.sh /usr/local/bin/
COPY write-env-hint.sh /usr/local/bin/
COPY guard-bash.sh /usr/local/bin/
COPY guard-fs.sh /usr/local/bin/
COPY install-claude-extras.sh /usr/local/bin/
COPY check-sp-current.sh /usr/local/bin/
COPY register-op-mcp.sh /usr/local/bin/
COPY credential-helper.sh /usr/local/bin/vibe-credential-helper
COPY vibe-copy.sh /usr/local/bin/vibe-copy
COPY vibe-open.sh /usr/local/bin/vibe-open
COPY vibe-delegate.mjs /usr/local/bin/vibe-delegate
# Model routing policy (2026-10-14): latest-in-class, lead cost ceiling,
# older-model pins. A library for vibe-delegate/codex-autonomy (imported by
# its .mjs name beside them) and the `vibe-models` CLI/hook via the symlink.
COPY --chown=root:root vibe-models.mjs /usr/local/bin/vibe-models.mjs
COPY --chown=root:root codex-context.mjs /usr/local/bin/codex-context
COPY --chown=root:root codex/context.md /usr/local/share/vibe/codex-context.md
COPY --chown=root:root taskandi-harness.md /usr/local/share/vibe/taskandi-harness.md
COPY --chown=root:root host-onboarding.py /usr/local/share/vibe/host-onboarding.py
COPY --chown=root:root vibe-agent.sh /usr/local/bin/vibe-agent
# Codex system policy layer (task_046). /etc/codex is Codex's system config
# layer on Unix, so requirements.toml constrains every user/project config,
# config.toml supplies the defaults, and hooks/hooks.json is the managed hook
# directory the requirements pin as the ONLY source of hooks. All three, plus
# the adapter that feeds Codex's PreToolUse JSON to the unchanged
# guard-bash.sh / guard-fs.sh and the liveness gate that proves the chain
# denies, are explicitly --chown=root:root: the session runs as `node`, and
# the whole point is that `node` cannot edit the thing that polices `node`.
# (--chown is needed even here, inside the USER node region, because COPY
# would otherwise keep the build context's ownership.) The sudoers block
# below still grants `node` exactly three root commands, none of which can
# write these paths. This line also copies codex/skills/ (task_047): the
# whole codex/ tree lands under /etc/codex/, so /etc/codex/skills is the
# system (Admin) skill root with no extra COPY needed, root-owned like
# everything else here.
COPY --chown=root:root codex/ /etc/codex/
# The unattended supervisor (task_048): it drives `codex app-server` for a
# Codex-led `$vsss` run, so like the guard chain it is root-owned — `node`
# must not be able to rewrite the thing that decides when to stop.
COPY --chown=root:root codex-supervisor.mjs /usr/local/bin/codex-supervisor
COPY --chown=root:root supervisor-control.mjs /usr/local/bin/supervisor-control.mjs
COPY --chown=root:root codex-rpc.mjs /usr/local/bin/codex-rpc.mjs
COPY --chown=root:root codex-errors.mjs /usr/local/bin/codex-errors.mjs
COPY --chown=root:root codex-completion.mjs /usr/local/bin/codex-completion.mjs
COPY --chown=root:root codex-autonomy.mjs /usr/local/bin/codex-autonomy
COPY --chown=root:root codex-stop-guard.mjs /usr/local/bin/codex-stop-guard
COPY --chown=root:root codex/vsss.md /usr/local/share/vibe/codex-vsss.md
COPY --chown=root:root taskandi-client.mjs /usr/local/bin/taskandi-client.mjs
COPY --chown=root:root taskandi-usage.mjs /usr/local/bin/taskandi-usage.mjs
COPY --chown=root:root mac-build.mjs /usr/local/bin/mac-build
COPY --chown=root:root mac-build-protocol.mjs /usr/local/bin/mac-build-protocol.mjs
# The `/vs --panel` runner (task_050): N independent, tool-less `codex exec`
# reviewers as N top-level processes, since Codex has no blind subagents.
# Root-owned next to the other Codex scripts — `node` must not be able to
# rewrite the file that builds the reviewers' argv.
COPY --chown=root:root codex-panel.mjs /usr/local/bin/codex-panel
COPY --chown=root:root codex-guard-adapter.sh /usr/local/bin/codex-guard-adapter
COPY --chown=root:root codex-guard-liveness.sh /usr/local/bin/codex-guard-liveness
# The UserPromptSubmit prefix hook (task_053): points the model at $vs/$vss/
# $vsss when the user types a leading-space ` /vs …` line in Codex's own
# terminal. It only adds context, never denies, but it is root-owned and
# feeds codex-guard-liveness's chain like the guard adapter beside it.
COPY --chown=root:root codex-prompt-prefix.sh /usr/local/bin/codex-prompt-prefix
# The Codex-led session entry point (task_049): it runs codex-guard-liveness
# and refuses to start Codex unless that gate exits 0, so it is root-owned
# for the same reason the gate is — `node` must not be able to rewrite the
# file that decides whether `node` gets a Codex session.
COPY --chown=root:root codex-entry.sh /usr/local/bin/codex-entry
# Remote control's helper (2026-10-06): codex-entry calls it to wait for the
# vibe-owned app-server and to pair phones, so it is root-owned with the rest
# of the chain codex-entry runs.
COPY --chown=root:root codex-remote.mjs /usr/local/bin/codex-remote
# The build-time gate for automatic Codex updates: the launcher installs the
# latest Codex, and this refuses to finish the image unless it still honours
# vibe's policy, supervisor protocol and hook events (the launcher then falls
# back to the last version that passed).
COPY --chown=root:root codex-compat-check.sh /usr/local/bin/codex-compat-check
# The /vsss keep-going guard: the Stop hook, in both runtimes, that refuses to
# let a live /vsss run end its turn on a question instead of an exit
# condition. Root-owned beside the other hook targets — `node` must not be
# able to rewrite the thing that decides whether a run may stop.
COPY --chown=root:root vsss-stop-guard.sh /usr/local/bin/vsss-stop-guard
# The capability inventory every agent is pointed at before it may say "I
# can't" (claude-md/capabilities.md, Codex session context). Read-only probes.
COPY --chown=root:root vibe-capabilities.sh /usr/local/bin/vibe-capabilities
# One command for "look at it" on the Mac account (vibe-capabilities names it).
COPY --chown=root:root vibe-shot.sh /usr/local/bin/vibe-shot
# Curated Claude Code agents + slash commands. Staged under /usr/local/share
# because /home/node/.claude is a persistent Docker volume at runtime — files
# COPY'd there at build time would be shadowed. install-claude-extras.sh syncs
# them into the volume on each container start.
COPY agents/ /usr/local/share/vibe/agents/
COPY commands/ /usr/local/share/vibe/commands/
COPY claude-md /usr/local/share/vibe/claude-md/
COPY hooks/ /usr/local/share/vibe/hooks/
COPY git-hooks/ /usr/local/share/vibe/git-hooks/
USER root
# Managed CLI code and command documents must not be replaceable by a session.
# Lock the shared ancestor too: a root-owned leaf below a writable parent is
# still renameable. Vendor updates are installed by rebuilding the image.
RUN chown -R root:root /usr/local/share/npm-global /usr/local/share/vibe && \
  chmod -R a+rX /usr/local/share/vibe && \
  chmod -R go-w /usr/local/share/npm-global /usr/local/share/vibe && \
  chown root:root /usr/local/share && chmod go-w /usr/local/share
# The bare `taskandi-client` name is a symlink to the .mjs beside it. It is
# created here, not next to its COPY above, because that COPY sits inside the
# USER node region and `node` cannot write /usr/local/bin.
RUN ln -sf taskandi-client.mjs /usr/local/bin/taskandi-client
# refresh-extra-domains.sh (task_042) gets its OWN sudoers entry rather than a
# widening of the init-firewall.sh rule: it can only ADD to the existing ipset,
# so granting it does not also grant a whole firewall rebuild. It exists because
# CDN-fronted extra domains (Akamai, Cloudflare) move edge IPs after
# init-firewall.sh's boot-time snapshot.
#
# The trailing `""` is load-bearing and easy to get backwards: in sudoers a
# command listed with NO argument list permits ANY arguments, and only an
# explicit empty string forbids them. Without it, `node` could pass hostnames
# to a root script whose whole job is widening the firewall. The script body
# also never reads its own argv, so this is belt and braces — but the rule is
# what makes it true for every future version of the script.
RUN chmod +x /usr/local/bin/init-firewall.sh /usr/local/bin/refresh-extra-domains.sh /usr/local/bin/setup-ssh.sh /usr/local/bin/setup-git.sh /usr/local/bin/write-env-hint.sh /usr/local/bin/guard-bash.sh /usr/local/bin/guard-fs.sh /usr/local/bin/install-claude-extras.sh /usr/local/bin/check-sp-current.sh /usr/local/bin/register-op-mcp.sh /usr/local/bin/vibe-credential-helper /usr/local/bin/vibe-copy /usr/local/bin/vibe-open /usr/local/bin/vibe-delegate /usr/local/bin/codex-context /usr/local/bin/codex-guard-adapter /usr/local/bin/codex-guard-liveness /usr/local/bin/codex-supervisor /usr/local/bin/codex-autonomy /usr/local/bin/codex-stop-guard /usr/local/bin/mac-build /usr/local/bin/taskandi-client /usr/local/bin/codex-panel /usr/local/bin/codex-entry /usr/local/bin/codex-remote /usr/local/bin/codex-prompt-prefix /usr/local/bin/vsss-stop-guard /usr/local/bin/vibe-capabilities /usr/local/bin/vibe-shot /usr/local/bin/vibe-agent /usr/local/bin/vibe-models.mjs && \
  ln -sf vibe-models.mjs /usr/local/bin/vibe-models && \
  chmod 0755 /etc/codex /etc/codex/hooks && \
  chmod 0644 /etc/codex/requirements.toml /etc/codex/config.toml /etc/codex/hooks/hooks.json && \
  chmod 0755 /etc/codex/skills /etc/codex/skills/vs /etc/codex/skills/vss /etc/codex/skills/vsss && \
  chmod 0644 /etc/codex/skills/vs/SKILL.md /etc/codex/skills/vss/SKILL.md /etc/codex/skills/vsss/SKILL.md && \
  echo "node ALL=(root) NOPASSWD: /usr/local/bin/init-firewall.sh" > /etc/sudoers.d/node-firewall && \
  echo "Defaults!/usr/local/bin/init-firewall.sh env_reset" >> /etc/sudoers.d/node-firewall && \
  echo 'node ALL=(root) NOPASSWD: /usr/local/bin/refresh-extra-domains.sh ""' >> /etc/sudoers.d/node-firewall && \
  echo "Defaults!/usr/local/bin/refresh-extra-domains.sh env_reset" >> /etc/sudoers.d/node-firewall && \
  echo "node ALL=(root) NOPASSWD: /usr/sbin/avahi-daemon --daemonize --no-drop-root" >> /etc/sudoers.d/node-firewall && \
  chmod 0440 /etc/sudoers.d/node-firewall
# The gate runs as root under the sqlite_home pin, so anything a future Codex
# initialises during its probes would land root-owned at the volume's mount
# point, be copied into a fresh vibe-codex-sqlite volume, and be unwritable
# for `node`. Empty it and hand it back to `node` afterwards.
RUN chmod 0755 /usr/local/bin/codex-compat-check && /usr/local/bin/codex-compat-check && \
  find /home/node/.codex-sqlite -mindepth 1 -delete && chown node:node /home/node/.codex-sqlite
# vibe's own version (the launcher passes VERSION as a build arg), read by
# codex-supervisor for its clientInfo.version. Late on purpose: a version bump
# invalidates this one small layer, not the toolchain above it.
ARG VIBE_VERSION=0.0.0-dev
RUN printf '%s\n' "$VIBE_VERSION" > /usr/local/share/vibe/VERSION && \
  chmod 0644 /usr/local/share/vibe/VERSION
USER node

# task_059: stamp the image so vibe can recognise its own leftovers after the
# vibe-dev tag has moved on. A dangling image is untagged by definition, so
# without a label there is no way to tell one of vibe's superseded builds from
# another project's — and a bare `docker image prune -f` would delete both.
# Labels are inherited by every child image built FROM this one, and by every
# container created from either, which is also what lets `vibe clean` find
# stopped containers whose image is long gone. LAST instruction on purpose: changing it invalidates one
# metadata layer, not the whole build cache. Keep the value in sync with
# VIBE_IMAGE_LABEL in the vibe launcher (smoke-test.py checks that they agree).
LABEL com.andeye.vibe.image="vibe-dev"
