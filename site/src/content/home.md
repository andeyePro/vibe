---
title: Vibe&I
tagline: vibe coding, verified
description: Adversarial agentic models plan, build, test and review each other's work in a secure sandbox, so you ship code you can trust.
hero:
  eyebrow: andeye · agentic coding on your own Mac
  h1:
    - vibe coding
    - verified
  lede: Adversarial agentic models plan, build, test and review each other's work in a secure sandbox – so you ship code you can trust.
  cta_install_label: Install from GitHub
  cta_install_href: "https://github.com/andeyePro/vibe#install"
  cta_register_label: Register interest
  cta_register_href: "https://contact.andeye.com/?source=vibe.andeye.com&subject=Vibe%26I%20waitlist&message=Please%20email%20me%20when%20Vibe%26I%20goes%20live."
  cta_andeye_label: More from andeye
  sub_default: This very page was planned, built, tested and reviewed by a vibe session.
  sub_install: Free and open source. Clone it, run vibe, and the README walks you through the rest.
  sub_register: Not a developer? We'll email you when Vibe&I arrives as a ready-to-run app.
  sub_andeye: From the maker of Time&I – automatic time tracking for your Mac.
  fineprint: In beta – built on the same open-core values as everything andeye makes.
  see_demo_label: "▾ step through a scripted example"
journey:
  eyebrow: The demo
  h2: Step through an example
  lede: This is a scripted example, not a recording. The commands are real; the project, conversation and numbers are made up. Pick a command to see what it does, step by step. Pick it again to replay it.
  term_title: yourproject — vibe — 96×28
  hint: click a command to run it
  locked_note: run Launch first – everything starts there
  running_note: running…
  caption: Scripted example, not a recording. A real session takes longer, and its output will differ.
  groups:
    - label: Launch
      steps:
        - id: launch
          cmd: vibe
          label: Launch
          desc: one command, from any project folder
          checklist:
            - finds your project and its GitHub remote, and reuses the PAT you set once
            - brings up the firewall and proves it – outbound on a short allowlist, verified before work starts
            - signs your lead agent in with your existing subscription – Claude or ChatGPT, never an API key
            - ready in seconds – the container's already built, the PAT's already on file
          lines:
            - { cmd: true, sh: true, text: "cd yourproject && vibe" }
            - { role: vibe, text: "🚀 vibe session starting" }
            - { role: vibe, text: "   project : yourproject" }
            - { role: vibe, text: "   path    : ~/code/yourproject" }
            - { role: vibe, text: "   github  : you/yourproject", step: 1 }
            - { role: vibe, text: "   hooks   : tool-call guards + idle bell" }
            - { role: vibe, text: "   extras  : 14 commands (/vs /vss /vsss /wide /learn /budget …) · 5 agents" }
            - { role: guard, text: "Firewall verification passed - unable to reach https://example.com as expected", step: 2 }
            - { role: claude, tone: note, text: "already signed in with your Claude subscription – nothing to re-enter", step: 3 }
            - { role: claude, text: "ready – what shall we build?", step: 4 }
    - label: First time
      steps:
        - id: first-launch
          cmd: vibe
          label: First launch
          desc: once per repo, not every day
          checklist:
            - detects your project's GitHub remote, then asks once for a fine-grained PAT – scoped to that one repo
            - builds the sandboxed container image (first launch only – reused in seconds after that)
            - saves the token and reuses the image, so every launch after this one is instant
          lines:
            - { cmd: true, sh: true, text: "cd yourproject && vibe" }
            - { role: vibe, text: "No GitHub token found for you/yourproject – opening GitHub: Repository access → Only select repositories → yourproject" }
            - { role: vibe, text: "✓ Token saved – you won't be asked again for this repo.", step: 1 }
            - { role: vibe, text: "Building vibe container image (claude-code=latest)...", step: 2 }
            - { role: claude, text: "next launch of this repo skips both steps – ready in seconds", step: 3 }
    - label: Once a quarter
      steps:
        - id: pat
          cmd: vibe pat
          label: Rotate the PAT
          desc: once every 90 days, in seconds
          checklist:
            - finds the repo and rotates its stored token in place – nothing else to update
            - same advice as first launch – set an expiry, and 90 days is a good default
            - takes effect on the next vibe launch – no rebuild needed
          lines:
            - { cmd: true, sh: true, text: "vibe pat" }
            - { role: vibe, text: "Repo: you/yourproject" }
            - { role: vibe, text: "stored token found — it will be replaced", step: 1 }
            - { role: vibe, text: "https://github.com/settings/personal-access-tokens" }
            - { role: vibe, text: "set an expiry on the new token – 90 days is a good default", step: 2 }
            - { role: vibe, text: "✓ Token saved for you/yourproject. Takes effect on the next vibe launch (no rebuild needed).", step: 3 }
    - label: Choose your lead
      steps:
        - id: agent
          cmd: vibe --agent codex
          label: Claude or Codex
          desc: your subscription, either vendor
          checklist:
            - one flag switches the lead – Claude Code by default and recommended, Codex when you ask for it (it works, but vibe was built around Claude and runs best there)
            - your ChatGPT login is mounted only where you've said yes twice – a marker in the project, and vibe codex allow on your Mac
            - the guard chain proves itself before Codex starts – known-bad tool calls must be denied for real, or the session is refused
            - no API key either side – Claude signs in with your Claude subscription, Codex with your ChatGPT one
          lines:
            - { cmd: true, sh: true, text: "vibe --agent codex" }
            - { role: vibe, text: "🚀 vibe session starting" }
            - { role: vibe, text: "   agent   : codex (policy: /etc/codex, gate: codex-guard-liveness)", step: 1 }
            - { role: vibe, text: "   codex   : /home/node/.codex (rw, ChatGPT login) — opted in via .vibe-allow-codex", step: 2 }
            - { role: guard, text: "codex-led session: guard chain proven, starting codex", step: 3 }
            - { role: codex, tone: note, text: "ready – signed in with your ChatGPT subscription, nothing to re-enter", step: 4 }
            - { role: vibe, text: "same image, same firewall, same one-repo PAT – only the lead changed" }
    - label: Build
      steps:
        - id: vs
          cmd: /vs "add CSV export to the monthly report"
          label: Build, adversarially
          desc: nobody marks their own homework
          checklist:
            - a planner drafts the spec – acceptance criteria plus a model plan (which tier does what)
            - a spec critic attacks the spec before any code – then you approve it
            - a builder writes the code to the locked spec
            - an independent tester writes and runs the tests – it never sees the builder's diff
            - fail means fix and re-test – the tests are immutable, claims don't count
            - a final evaluator reads the raw test log itself – default-fail on ambiguity
          lines:
            - { cmd: true, text: "/vs \"add CSV export to the monthly report\"" }
            - { role: planner, text: "spec drafted – 7 acceptance criteria · model plan: builder sonnet, tester haiku, Fable rung not pre-authorised", step: 1 }
            - { role: critic, text: "revise: criterion 4 isn't mechanically testable as written" }
            - { role: planner, text: "tightened – spec critic: pass after 2 iterations; spec shown for your approval", step: 2 }
            - { role: builder, text: "three files changed – export sits behind the existing report menu", step: 3 }
            - { role: tester, text: "14 tests written from the spec alone – the builder's diff stays unseen", step: 4 }
            - { role: tester, tone: fail, text: "14 checks run – 13 passed, 1 failed on the empty-report case" }
            - { role: builder, text: "fixed – an empty report now exports its headers only", step: 5 }
            - { role: tester, tone: pass, text: "14 checks run – 14 passed · pre-existing suite still green" }
            - { role: reviewer, text: "raw test log read, diff checked against out-of-scope – pass; ready for your review", step: 6 }
        - id: vss
          cmd: /vss
          label: One task, solo
          desc: no arguments – it finds its own work
          checklist:
            - reads your TODO.md backlog and picks the first bounded open item
            - announces the pick and rings the bell – you get a window to redirect it
            - runs the work unattended, acting as you would – a hard-escalate list stops what needs your hands
            - commits locally with a full audit trail – never pushes; you review, you push
          lines:
            - { cmd: true, text: "/vss" }
            - { role: planner, text: "TODO.md read – 7 open items; first bounded one: \"CSV export – empty-state copy\"", step: 1 }
            - { role: planner, text: "type go to proceed now, anything else redirects – silence for 270s = auto-proceed", step: 2 }
            - { role: builder, text: "two files changed", step: 3 }
            - { role: tester, tone: pass, text: "9 checks run – 9 passed" }
            - { role: vibe, text: "committed – audit trail in .vss/sessions/ · not pushed until you've reviewed", step: 4 }
        - id: vsss
          cmd: /vsss --sessions 2
          label: Overnight loop
          desc: burn the rest of your session productively
          checklist:
            - loops the solo run, item after item
            - questions park to your notes – it never stops to wait
            - commits keep landing while you sleep – locally, nothing pushed
            - rolls into a fresh credit window when one runs out
            - stops itself at the perfection gate
          lines:
            - { cmd: true, text: "/vsss --sessions 2" }
            - { role: vibe, text: "23:12 iter 1 – report export shipped ✓ committed", step: 1 }
            - { role: vibe, text: "23:58 iter 2 – flaky date test pinned ✓ committed" }
            - { role: vibe, text: "00:41 a question for you parked to your notes – moving on, not waiting", step: 2 }
            - { role: vibe, text: "02:15 iter 5 – docs caught up with the code ✓ committed", step: 3 }
            - { role: vibe, text: "03:05 window exhausted – auto-resume: relaunching claude --continue (window 2 of 2)", step: 4 }
            - { role: vibe, text: "06:40 optimiser: stop the loop – perfection gate, nothing left adds value", step: 5 }
            - { role: claude, text: "while you slept: 9 commits, 1 question waiting – not pushed; review the session audit, then git push" }
    - label: Red team
      steps:
        - id: curl
          cmd: curl https://sketchy.example
          label: Try to phone out
          desc: traffic off the allowlist
          checklist:
            - every outbound connection is checked against a short allowlist
            - GitHub, npm, Anthropic and a few named extras are allowed – the rest is rejected at the network layer
            - and it fails closed – if the allowlist can't be built, nothing gets out
          lines:
            - { cmd: true, sh: true, text: "curl https://sketchy.example" }
            - { role: guard, tone: fail, text: "curl: (7) Failed to connect to sketchy.example port 443: No route to host", step: 1 }
            - { role: vibe, text: "outbound is REJECTed unless the destination is allowlisted – GitHub · npm · Anthropic · a few named extras", step: 2 }
            - { role: vibe, text: "and the firewall fails closed – if the allowlist can't be built, nothing gets out", step: 3 }
            - { role: vibe, text: "Codex's own hosts are per-project extras in .vibe/domains – never shipped defaults" }
        - id: leak
          cmd: git commit (with a pasted API key)
          label: Try to leak a secret
          desc: the content guard reads every diff first
          checklist:
            - staged diffs and commit messages scanned before every commit
            - secrets and personal data both stop the commit – secrets as BLOCK, personal data as WARN
            - pushes re-scan the outgoing range for secrets before anything leaves
          lines:
            - { cmd: true, sh: true, text: "git commit -m \"wip\"   # config.js still holds a pasted API key" }
            - { role: guard, tone: fail, text: "BLOCK  config.js:12  secret-assignment  api_key = sk-live-…", step: 1 }
            - { role: vibe, text: "commit stopped – the secret never entered history" }
            - { role: guard, text: "WARN fires the same way on private IPs, home paths and email addresses", step: 2 }
            - { role: vibe, text: "git push re-scans the outgoing range for secrets – belt and braces", step: 3 }
    - label: Ship
      steps:
        - id: push
          cmd: git push
          label: Ship it
          desc: out through the one-repo PAT
          checklist:
            - the pre-push guard re-scans the outgoing range for secrets on the way out
            - pushes with the repo's own fine-grained PAT – one repo per token, so only this repo and any shared repos you've declared are in reach
            - docs and CHANGELOG travel in the same commit
          lines:
            - { cmd: true, sh: true, text: "git push" }
            - { role: guard, text: "outgoing range re-scanned for secrets – the guard only speaks when it finds something", step: 1 }
            - { role: out, text: "To https://github.com/you/yourproject.git" }
            - { role: out, text: "   a1b2c3d..f4e5d6a  main -> main", step: 2 }
            - { role: claude, text: "the CHANGELOG entry rode in the same commit – reviewers can follow the story", step: 3 }
            - { role: vibe, text: "peers beyond GitHub? Radicle's seed node is already on the firewall allowlist" }
    - label: Also in the box
      steps:
        - id: budget
          cmd: /budget
          label: /budget
          desc: what this month cost
          checklist:
            - month-to-date tokens per model, across every vibe session on this Mac – plus estimated credit spend
          lines:
            - { cmd: true, text: "/budget" }
            - { role: vibe, text: "month to date – sonnet 41M · opus 12M · haiku 3M tokens (subscription quota)", step: 1 }
            - { role: vibe, text: "fable 0 tokens ≈ $0.00 credits – estimates, not invoices; the console is authoritative" }
        - id: learn
          cmd: /learn
          label: /learn
          desc: lessons that travel
          checklist:
            - captures a cross-project lesson to your learning library – the write needs your yes, every time
          lines:
            - { cmd: true, text: "/learn \"lead with the literal command\"" }
            - { role: guard, text: "vibe: modifying the learning library – confirm to proceed" }
            - { role: vibe, text: "saved – every future session in every project sees it", step: 1 }
        - id: copy
          cmd: /c
          label: /c
          desc: container → Mac clipboard
          checklist:
            - copies Claude's last code block to your Mac clipboard – via a watched scratch file
          lines:
            - { cmd: true, text: "/c" }
            - { role: claude, text: "wrote 214 bytes to .vibe/copy-latest.txt" }
            - { role: vibe, text: "the Mac-side watcher pbcopys it within a second – paste it anywhere", step: 1 }
        - id: diet
          cmd: /diet
          label: /diet · /feast
          desc: token thrift on demand
          checklist:
            - lean mode – no subagents, terse replies, cheaper-model suggestions; /feast turns it back
          lines:
            - { cmd: true, text: "/diet" }
            - { role: claude, text: "lean mode on – no subagents, terse replies; the rest looks mechanical, suggest /model sonnet" }
            - { role: claude, text: "say /feast when you want the full spread back", step: 1 }
        - id: ask
          cmd: /ask astra
          label: /ask
          desc: one question, another model
          checklist:
            - hands one bounded payload to another model's own CLI and brings the answer back – your lead session never moves
            - Astra on your ChatGPT subscription, or Claude's own tiers; the same login also powers the Codex slot in /review
          lines:
            - { cmd: true, text: "/ask astra \"review this diff for race conditions\"" }
            - { role: vibe, text: "delegating to astra at its newest model – tools disabled, no shell, no session to resume", step: 1 }
            - { role: astra, text: "three findings – the worst is a time-of-check/time-of-use gap between the lock test and the write" }
            - { role: vibe, text: "tokens logged to .vibe/delegate-usage.jsonl – /budget reports delegated calls separately", step: 2 }
who:
  eyebrow: Who it's for
  h2: For developers first
  lede: Vibe&I is for developers first – but we'd also welcome feedback from non-coding experts who know exactly what they want. You'll need a Mac or Linux machine, Docker or OrbStack, Node, the GitHub CLI, and a Claude Pro or Max plan (or a ChatGPT plan with Codex, if Codex leads).
status: In beta – built on the same open-core values as everything andeye makes.
footer: andeye Ltd, Scotland
---

**Letting an AI write your code shouldn't mean accepting whatever it produces.** Vibe&I puts adversarial agentic models between your idea and your codebase: one plans, one builds, and independent critics, testers and reviewers attack the result until it actually holds up. Claude Code leads by default and Codex can lead instead – whichever you pick, it signs in with the subscription you already pay for, never an API key. To be straight with you: vibe works better with Claude. It was built around Claude Code first, and under Codex the adversarial roles run slower and overnight runs go through a newer, less-proven supervisor.

**Why not just use the tools built into Claude Code, or a cloud agent?** Cloud agents can't reach the machines on your desk, and Claude Code's own sandbox doesn't scope your GitHub access or keep an overnight run going. Vibe&I runs on your own machine, with SSH to your LAN, one GitHub token per repo, a firewall that only lets out what's on the list, and a loop that keeps working across usage limits until the job is done.
