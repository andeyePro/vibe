"""Phase 1a: real helper processes against fake vendor CLIs, no network/auth.

Positive controls capture exact argv/stdin, JSON and usage. Negative controls
must make zero paid calls or reject malformed output, never pass vacuously.
"""
from smoke._core import *
from smoke._core import _isolate_extras_env, _source_vibe_call

DELEGATE = REPO / "devcontainer/vibe-delegate.mjs"


# A Codex model catalog with decoys: older versions of each class, and a
# HIDDEN newer Sol that must never be picked. Latest listed per class is what
# vibe-models resolves a class name to (2026-10-14 routing policy).
FIXTURE_CATALOG = {"models": [
    {"slug": "gpt-6.1-sol", "visibility": "list"},
    {"slug": "gpt-6-astra", "visibility": "list"},
    {"slug": "gpt-6-sol", "visibility": "list"},
    {"slug": "gpt-6-luna", "visibility": "list"},
    {"slug": "gpt-7-sol", "visibility": "hide"},
    {"slug": "gpt-5.6-sol", "visibility": "list"},
    {"slug": "gpt-5.6-terra", "visibility": "list"},
    {"slug": "gpt-5.6-luna", "visibility": "list"},
    {"slug": "gpt-5.5", "visibility": "hide"},
]}
FIXTURE_LATEST = {"astra": "gpt-6-astra", "sol": "gpt-6.1-sol", "luna": "gpt-6-luna", "terra": "gpt-5.6-terra"}


def _write_catalog(home):
    (home / ".codex" / "models_cache.json").write_text(json.dumps(FIXTURE_CATALOG))


def _delegate_fixture(root, lead="gpt-6-astra"):
    home = root / "home"
    home.mkdir()
    (home / ".codex").mkdir()
    _write_catalog(home)
    bins = root / "bin"
    bins.mkdir()
    workspace = root / "repo"
    workspace.mkdir()
    (workspace / ".vibe").mkdir()
    env = _isolate_extras_env({**os.environ, "HOME": str(home),
        "PATH": str(bins) + os.pathsep + os.environ["PATH"]})
    # The cost ceiling needs a lead. Default: the top OpenAI tier, so tests
    # written before the ceiling keep their meaning; ceiling tests pass lower.
    for k in ("CODEX_THREAD_ID", "CLAUDE_CODE_SESSION_ID", "VIBE_MODELS_NOW"):
        env.pop(k, None)
    if lead:
        env["VIBE_LEAD_MODEL"] = lead
    else:
        env.pop("VIBE_LEAD_MODEL", None)
    # Real git sees only this throwaway repo; vendor stubs see no host credentials.
    run(["git", "init", "-q", str(workspace)], env=env)
    stub = r'''
import json, os, sys
from pathlib import Path
home = Path(os.environ["HOME"])
fixture = json.loads((home / "fixture.json").read_text())
args = sys.argv[1:]
vendor = Path(sys.argv[0]).name
data = sys.stdin.read()
with (home / "calls.jsonl").open("a") as f:
    f.write(json.dumps({"vendor": vendor, "args": args, "input": data,
        "cwd": os.getcwd(), "env": dict(os.environ)}) + "\n")
# A --settings value that is a FILE is private to the helper's scratch dir and
# gone after the call: snapshot it while it exists so tests can inspect it.
if "--settings" in args:
    _sp = args[args.index("--settings") + 1]
    if os.path.isfile(_sp):
        (home / "settings-seen.json").write_text(Path(_sp).read_text())
if vendor == "codex" and args == ["--version"]:
    print(fixture.get("version", "codex-cli 0.154.0"))
    sys.exit(0)
if vendor == "codex" and "status" in args:
    print(fixture.get("login", "Logged in using ChatGPT"), file=sys.stderr)
    sys.exit(fixture.get("login_exit", 0))
if fixture.get("connection_fail_first") and (vendor == "claude" or "exec" in args):
    counter = home / "conn-count"
    n = int(counter.read_text()) if counter.exists() else 0
    counter.write_text(str(n + 1))
    if n == 0:
        print("stream error: error sending request: tcp connect error: Connection refused (os error 111)",
              file=sys.stderr)
        sys.exit(1)
if fixture.get("exit"):
    print("PRIVATE_PROVIDER_ERROR", file=sys.stderr)
    sys.exit(fixture["exit"])
if vendor == "codex":
    schema = json.loads(Path(args[args.index("--output-schema") + 1]).read_text())
    (home / "schema.json").write_text(json.dumps(schema))
    answer = fixture.get("answer", {"answer": "A useful answer"})
    Path(args[args.index("--output-last-message") + 1]).write_text(
        answer if isinstance(answer, str) else json.dumps(answer))
    for event in fixture.get("events", [
        {"type": "turn.completed", "usage": {
            "input_tokens": 5000, "cached_input_tokens": 1000, "output_tokens": 44}}]):
        print(event if isinstance(event, str) else json.dumps(event))
else:
    response = fixture.get("response", {"type": "result", "subtype": "success",
        "is_error": False, "result": "Claude answer", "modelUsage": {"served-fixture": {}},
        "usage": {"input_tokens": 100, "cache_creation_input_tokens": 20000,
            "cache_read_input_tokens": 7000, "output_tokens": 30,
            "cache_creation": {"ephemeral_5m_input_tokens": 40}}})
    print(response if isinstance(response, str) else json.dumps(response))
'''
    for name in ("codex", "claude"):
        path = bins / name
        path.write_text(f"#!{sys.executable}\n" + stub)
        path.chmod(0o755)
    (home / "fixture.json").write_text("{}")
    return workspace, home, env


def _delegate_call(workspace, home, env, args, fixture=None, payload="Task\nlarge payload\n", cwd=None):
    (home / "fixture.json").write_text(json.dumps(fixture or {}))
    (home / "calls.jsonl").write_text("")
    result = run(["node", str(DELEGATE), *args], cwd=cwd or workspace, env=env, input=payload)
    calls = [json.loads(line) for line in (home / "calls.jsonl").read_text().splitlines()]
    return result, calls


def test_delegate_astra_contract():
    print("\n[delegate] Astra CLI boundary, schema and token accounting")
    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        env.update({k: "DO_NOT_FORWARD" for k in (
            "OPENAI_API_KEY", "CODEX_API_KEY", "ANTHROPIC_API_KEY", "GITHUB_TOKEN",
            "GEMINI_API_KEY", "CLAUDE_CODE_OAUTH_TOKEN", "CLAUDECODE")})
        payload = 'Explain these bulk logs: $(touch INJECTION); `echo unsafe`\n"quoted"\n'
        r, calls = _delegate_call(workspace, home, env, ["ask", "astra"], payload=payload)
        check("[delegate] Astra succeeds", r.returncode == 0, r.stderr)
        if r.returncode:
            return
        result = json.loads(r.stdout)
        check("[delegate] exact answer and actual tokens (cache not double counted)",
              result["answer"] == "A useful answer" and result["usage"]["total_tokens"] == 5044, r.stdout)
        check("[delegate] version floor, one login probe, exactly one exec",
              len(calls) == 3 and calls[0]["args"] == ["--version"], str(calls))
        call = calls[-1]
        argv = call["args"]
        check("[delegate] exact requested model, structured response and JSON events",
              argv[:3] == ["exec", "-m", "gpt-6-astra"] and
              all(flag in argv for flag in ("--output-schema", "--json", "--ephemeral")), str(argv))
        check("[delegate] schema closed and answer required",
              json.loads((home / "schema.json").read_text()) == {
                  "type": "object", "properties": {"answer": {"type": "string"}},
                  "required": ["answer"], "additionalProperties": False}, "")
        check("[delegate] tools restricted; no bypass or session resume",
              all(x in argv for x in ("--ignore-user-config", "read-only", 'approval_policy="never"',
                  'forced_login_method="chatgpt"', 'agents.enabled=false', 'web_search="disabled"',
                  "shell_tool", "unified_exec", "apps", "multi_agent")) and
              not any("bypass" in x or x == "resume" for x in argv), str(argv))
        check("[delegate] payload literal on stdin, absent from argv",
              call["input"].endswith(payload) and payload not in argv and
              not (workspace / "INJECTION").exists(), "")
        check("[delegate] private cwd outside repo and cleaned up",
              call["cwd"] != str(workspace) and not Path(call["cwd"]).exists(), call["cwd"])
        check("[delegate] credentials/env never forwarded across vendors",
              "DO_NOT_FORWARD" not in json.dumps(calls) and
              call["env"]["CODEX_HOME"] == str(home / ".codex"), "")


def test_delegate_failures():
    print("\n[delegate] refusals, bad JSON, usage and billing errors fail closed")
    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        cases = [
            ("API login", {"login": "Logged in using an API key: PRIVATE_KEY"}),
            ("no login", {"login_exit": 1}),
            ("old CLI", {"version": "codex-cli 0.153.4"}),
            ("unparseable version", {"version": "codex-cli"}),
            ("CLI failure", {"exit": 1}),
            ("prose answer", {"answer": "Sorry, unable to review"}),
            ("wrong answer shape", {"answer": {"findings": []}}),
            ("missing usage", {"events": [{"type": "turn.completed"}]}),
            ("no completion", {"events": [{"type": "turn.started"}]}),
            ("bad event", {"events": ["not JSON"]}),
            ("failed event", {"events": [{"type": "turn.failed"}]}),
            ("invalid counts", {"events": [{"type": "turn.completed", "usage": {
                "input_tokens": 2, "output_tokens": -1, "cached_input_tokens": 0}}]}),
        ]
        for label, fixture in cases:
            r, calls = _delegate_call(workspace, home, env, ["ask", "astra"], fixture)
            check(f"[delegate] {label} rejected", r.returncode != 0 and not r.stdout, r.stdout)
            check(f"[delegate] {label} diagnostics do not leak vendor output",
                  "PRIVATE_" not in r.stderr, r.stderr)
            if label in ("API login", "no login"):
                check(f"[delegate] {label} invokes no model", len(calls) == 2, str(calls))
            if label in ("old CLI", "unparseable version"):
                check(f"[delegate] {label} stops before the login probe", len(calls) == 1, str(calls))
        # No login dir at all (project not opted in): name the opt-in, make no call.
        import shutil
        shutil.rmtree(home / ".codex", ignore_errors=True)
        r, calls = _delegate_call(workspace, home, env, ["ask", "astra"])
        check("[delegate] unmounted login dir names the per-project opt-in and makes no call",
              r.returncode != 0 and not calls and ".vibe-allow-codex" in r.stderr, r.stderr)
        (home / ".codex").mkdir()
        _write_catalog(home)
        for args, payload in [(["ask", "unknown"], "task"), (["ask", "astra"], ""),
                              (["ask", "astra", "--bypass"], "task")]:
            r, calls = _delegate_call(workspace, home, env, args, payload=payload)
            check("[delegate] invalid invocation makes no call", r.returncode != 0 and not calls, r.stderr)


def test_delegate_claude_routes():
    print("\n[delegate] Claude rungs, per-task consent, configurable billing")
    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        env["VIBE_FABLE_CREDITS_OK"] = "1"
        env["CLAUDECODE"] = "nested-session"
        for model in ("opus", "sonnet", "haiku"):
            r, calls = _delegate_call(workspace, home, env, ["ask", model])
            check(f"[delegate] {model} one-shot succeeds", r.returncode == 0 and len(calls) == 1, r.stderr)
            if r.returncode:
                continue
            result = json.loads(r.stdout)
            args = calls[0]["args"]
            check(f"[delegate] {model} fixed CLI contract",
                  args[:5] == ["-p", "--model", model, "--output-format", "json"] and
                  args[args.index("--tools") + 1] == "" and "--safe-mode" in args and
                  "--strict-mcp-config" in args and "--no-session-persistence" in args and
                  "CLAUDECODE" not in calls[0]["env"], str(args))
            check(f"[delegate] {model} includes all cache components and served model",
                  result["usage"]["total_tokens"] == 27130 and
                  result["usage"]["ephemeral_5m_input_tokens"] == 40 and
                  result["served_models"] == ["served-fixture"], r.stdout)
        r, calls = _delegate_call(workspace, home, env, ["ask", "fable"])
        check("[delegate] standing launch consent cannot authorise Fable", r.returncode != 0 and not calls, r.stderr)
        r, calls = _delegate_call(workspace, home, env, ["ask", "fable", "--consent-credits"])
        check("[delegate] explicit task consent permits Fable", r.returncode == 0 and len(calls) == 1, r.stderr)
        for billing in ("credits", "api"):
            paid_env = {**env, "VIBE_CLAUDE_P_BILLING": billing,
                        "VIBE_CLAUDE_P_SETTINGS": str(home / "route.json"),
                        "VIBE_CLAUDE_P_CONFIG_DIR": str(home / "paid-config")}
            r, calls = _delegate_call(workspace, home, paid_env, ["ask", "opus"])
            check(f"[delegate] {billing} blocked without task consent", r.returncode != 0 and not calls, r.stderr)
            r, calls = _delegate_call(workspace, home, paid_env, ["ask", "opus", "--consent-credits"])
            check(f"[delegate] {billing} configured without code or credential handling",
                  r.returncode == 0 and len(calls) == 1 and str(home / "route.json") in calls[0]["args"] and
                  calls[0]["env"]["CLAUDE_CONFIG_DIR"] == str(home / "paid-config"), r.stderr)
        for response in ("prose", {"type": "result", "is_error": True, "result": "quota exceeded"},
                         {"type": "result", "subtype": "success", "is_error": False, "result": "answer"}):
            r, _ = _delegate_call(workspace, home, env, ["ask", "haiku"], {"response": response})
            check("[delegate] Claude bad/error/missing-usage result rejected", r.returncode != 0 and not r.stdout, r.stdout)


def test_delegate_review_policy():
    print("\n[delegate] per-project policy and JSON review contract")
    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        policy = workspace / ".vibe/review-slots"
        for content, expected in [(None, {"gemini": True, "codex": True}),
                ("# local overrides\ncodex=off\n", {"gemini": True, "codex": False}),
                ("gemini=off\ncodex=on\n", {"gemini": False, "codex": True}),
                ("\n# defaults\n", {"gemini": True, "codex": True})]:
            if content is not None:
                policy.write_text(content)
            r, calls = _delegate_call(workspace, home, env, ["slots"])
            check("[delegate] policy defaults/override", r.returncode == 0 and json.loads(r.stdout) == expected and not calls, r.stderr)
        policy.write_text("codex=off\n")
        r, calls = _delegate_call(workspace, home, env, ["review", "codex"])
        check("[delegate] disabled explicit reviewer launches nothing", r.returncode != 0 and not calls, r.stderr)
        r, calls = _delegate_call(workspace, home, env, ["ask", "astra"])
        check("[delegate] explicit ask independent of review policy", r.returncode != 0 and not calls and not r.stdout and ".vibe/review-slots" in r.stderr and "codex=off" in r.stderr, r.stderr)
        # The policy is resolved from the git ROOT: invoked from a subdirectory
        # it must still be found (fail-open one directory down was the bug).
        sub = workspace / "sub"; sub.mkdir(exist_ok=True)
        r, calls = _delegate_call(workspace, home, env, ["slots"], cwd=sub)
        check("[delegate] policy honoured from a subdirectory",
              r.returncode == 0 and json.loads(r.stdout) == {"gemini": True, "codex": False} and not calls, r.stderr)
        r, calls = _delegate_call(workspace, home, env, ["review", "codex"], cwd=sub)
        check("[delegate] disabled reviewer stays disabled from a subdirectory", r.returncode != 0 and not calls, r.stderr)
        r, calls = _delegate_call(workspace, home, env, ["slots"], cwd=home)
        check("[delegate] outside a git work tree the policy call refuses", r.returncode != 0 and not calls, r.stderr)
        for content in ("codex=off\ncodex=on\n", "claude=off\n", "codex=yes\n"):
            policy.write_text(content)
            r, calls = _delegate_call(workspace, home, env, ["slots"])
            check("[delegate] malformed/duplicate policy fails closed", r.returncode != 0 and not calls, r.stderr)
        policy.write_text("codex=on\n")
        run(["git", "-C", str(workspace), "add", ".vibe/review-slots"], env=env)
        r, calls = _delegate_call(workspace, home, env, ["slots"])
        check("[delegate] tracked policy refused", r.returncode != 0 and not calls, r.stderr)
        run(["git", "-C", str(workspace), "rm", "--cached", ".vibe/review-slots"], env=env)
        policy.unlink()
        policy.symlink_to(home / "fixture.json")
        r, calls = _delegate_call(workspace, home, env, ["slots"])
        check("[delegate] symlink policy refused", r.returncode != 0 and not calls, r.stderr)
        policy.unlink()
        good = {"verdict": "FAIL", "summary": "A correctness bug", "findings": [
            {"severity": "BLOCKING", "file": "file.py", "line": 7, "message": "Missing return"}]}
        r, calls = _delegate_call(workspace, home, env, ["review", "codex"], {"answer": good}, payload="SAVED TARGET DIFF")
        check("[delegate] review preserves structured findings and supplied target",
              r.returncode == 0 and json.loads(r.stdout)["findings"] == good["findings"] and
              calls[-1]["input"].endswith("SAVED TARGET DIFF"), r.stderr)
        for answer in ({**good, "verdict": "PASS"}, {**good, "findings": [{"message": "bad shape"}]},
                       "BLOCKING file.py:7 - prose", {**good, "verdict": "UNKNOWN"}):
            r, _ = _delegate_call(workspace, home, env, ["review", "codex"], {"answer": answer})
            check("[delegate] invalid review never becomes PASS", r.returncode != 0 and not r.stdout, r.stdout)


def test_delegate_ask_policy_and_argv():
    print("\n[delegate] ask astra policy enforcement and Claude argv golden")
    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        policy = workspace / ".vibe/review-slots"
        
        # AC2a: codex=off leaves ask haiku/sonnet/opus unaffected
        policy.write_text("codex=off\n")
        for model in ("haiku", "sonnet", "opus"):
            r, calls = _delegate_call(workspace, home, env, ["ask", model])
            check(f"[delegate] {model} works with codex=off", r.returncode == 0 and len(calls) == 1, r.stderr)
        
        # AC2b: gemini=off alone, empty policy, no policy file all leave ask astra working
        policy.write_text("gemini=off\n")
        r, calls = _delegate_call(workspace, home, env, ["ask", "astra"])
        check("[delegate] ask astra works with gemini=off alone", r.returncode == 0 and len(calls) == 3, r.stderr)
        
        policy.write_text("\n")
        r, calls = _delegate_call(workspace, home, env, ["ask", "astra"])
        check("[delegate] ask astra works with empty policy", r.returncode == 0 and len(calls) == 3, r.stderr)
        
        policy.unlink()
        r, calls = _delegate_call(workspace, home, env, ["ask", "astra"])
        check("[delegate] ask astra works with no policy file", r.returncode == 0 and len(calls) == 3, r.stderr)
        
        # AC2c: policy failures (tracked, symlink, duplicate, unknown) make ask astra fail with zero calls
        policy.write_text("codex=on\n")
        run(["git", "-C", str(workspace), "add", ".vibe/review-slots"], env=env)
        r, calls = _delegate_call(workspace, home, env, ["ask", "astra"])
        check("[delegate] ask astra fails with tracked policy", r.returncode != 0 and not calls, r.stderr)
        run(["git", "-C", str(workspace), "rm", "-q", "--cached", ".vibe/review-slots"], env=env)
        
        policy.unlink()
        policy.symlink_to(home / "fixture.json")
        r, calls = _delegate_call(workspace, home, env, ["ask", "astra"])
        check("[delegate] ask astra fails with symlinked policy", r.returncode != 0 and not calls, r.stderr)
        
        policy.unlink()
        policy.write_text("codex=on\ncodex=off\n")
        r, calls = _delegate_call(workspace, home, env, ["ask", "astra"])
        check("[delegate] ask astra fails with duplicate policy entries", r.returncode != 0 and not calls, r.stderr)
        
        policy.write_text("unknown=value\n")
        r, calls = _delegate_call(workspace, home, env, ["ask", "astra"])
        check("[delegate] ask astra fails with unknown policy entry", r.returncode != 0 and not calls, r.stderr)
        
        # AC3a: ask astra outside git work tree exits non-zero with zero calls
        policy.unlink()
        r, calls = _delegate_call(workspace, home, env, ["ask", "astra"], cwd=home)
        check("[delegate] ask astra fails outside git work tree", r.returncode != 0 and not calls, r.stderr)
        
        # AC3b: ask haiku outside git work tree is unchanged (exit 0)
        r, calls = _delegate_call(workspace, home, env, ["ask", "haiku"], cwd=home)
        check("[delegate] ask haiku works outside git work tree", r.returncode == 0 and len(calls) == 1, r.stderr)
        
        # AC4: Claude leg argv is pinned as golden in subscription and billed modes
        # Subscription mode: check the exact argv
        if policy.exists():
            policy.unlink()  # Ensure no policy file interference
        r, calls = _delegate_call(workspace, home, env, ["ask", "haiku"])
        check("[delegate] ask haiku makes one call", r.returncode == 0 and len(calls) == 1, r.stderr)
        if calls:
            argv = calls[0]["args"]
            golden = ['-p', '--model', 'haiku', '--output-format', 'json', '--safe-mode',
                      '--tools', '', '--strict-mcp-config', '--mcp-config', '{"mcpServers":{}}',
                      '--setting-sources', 'user', '--permission-mode', 'plan',
                      '--permission-prompts', 'none', '--no-session-persistence',
                      '--disable-slash-commands', '--settings', '{"forceLoginMethod":"claudeai"}']
            check("[delegate] subscription claude argv equals the golden vector exactly", argv == golden, str(argv))
            check("[delegate] golden has no dontAsk and no disableAllHooks",
                  "dontAsk" not in argv and "disableAllHooks" not in str(argv), str(argv))

        # Billed mode: check argv with settings path
        paid_env = {**env, "VIBE_CLAUDE_P_BILLING": "credits",
                    "VIBE_CLAUDE_P_SETTINGS": str(home / "route.json"),
                    "VIBE_CLAUDE_P_CONFIG_DIR": str(home / "paid-config")}
        r, calls = _delegate_call(workspace, home, paid_env, ["ask", "opus", "--consent-credits"])
        check("[delegate] billed opus makes one call", r.returncode == 0 and len(calls) == 1, r.stderr)
        if calls:
            argv = calls[0]["args"]
            golden_billed = ['-p', '--model', 'opus', '--output-format', 'json', '--safe-mode',
                             '--tools', '', '--strict-mcp-config', '--mcp-config', '{"mcpServers":{}}',
                             '--setting-sources', 'user', '--permission-mode', 'plan',
                             '--permission-prompts', 'none', '--no-session-persistence',
                             '--disable-slash-commands', '--settings', str(home / "route.json")]
            check("[delegate] billed claude argv equals the golden vector with the settings path", argv == golden_billed, str(argv))


def test_codex_dir_mode_warning() -> None:
    """AC5: launcher exposes _codex_dir_mode_warning function that warns when
    the Codex login directory is readable by group or others."""
    print("\n[codex] directory mode warning for readable .codex dir")
    
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        home = tmp / "home"
        home.mkdir()
        
        # Create test directories with different modes
        for mode_val, should_warn in [
            (0o700, False),   # rwx------
            (0o755, True),    # rwxr-xr-x
            (0o750, True),    # rwxr-x---
            (0o705, True),    # rwx--r-x
            (0o704, True),    # rwx--r--
            (0o701, True),    # rwx-----x
            (0o702, True),    # rwx-----w
        ]:
            codex_dir = home / f"codex_{oct(mode_val)}"
            codex_dir.mkdir()
            codex_dir.chmod(mode_val)
            
            env = _t14_env(home)
            r = _source_vibe_call(env, f'_codex_dir_mode_warning "{codex_dir}"')
            
            if should_warn:
                check(f"[codex] mode {oct(mode_val)} warns",
                      r.returncode == 0 and "chmod 700" in r.stderr and str(codex_dir) in r.stderr,
                      f"rc={r.returncode} stderr={r.stderr}")
            else:
                check(f"[codex] mode {oct(mode_val)} is silent",
                      r.returncode == 0 and "chmod" not in r.stderr,
                      f"rc={r.returncode} stderr={r.stderr}")
            
            # Mode should not be changed
            import stat
            actual_mode = stat.S_IMODE(codex_dir.stat().st_mode)
            check(f"[codex] mode {oct(mode_val)} unchanged after warning",
                  actual_mode == mode_val,
                  f"was {oct(mode_val)}, now {oct(actual_mode)}")
        
        # Four-digit modes: judge on last three digits
        four_digit_dir = home / "codex_four_digit"
        four_digit_dir.mkdir()
        four_digit_dir.chmod(0o1755)  # stickybit + rwxr-xr-x
        
        env = _t14_env(home)
        r = _source_vibe_call(env, f'_codex_dir_mode_warning "{four_digit_dir}"')
        check("[codex] four-digit mode 1755 warns (last three digits have group/others perms)",
              r.returncode == 0 and "chmod 700" in r.stderr,
              f"stderr={r.stderr}")
        
        four_digit_silent = home / "codex_four_digit_silent"
        four_digit_silent.mkdir()
        four_digit_silent.chmod(0o4700)  # setuid + rwx------
        
        r = _source_vibe_call(env, f'_codex_dir_mode_warning "{four_digit_silent}"')
        check("[codex] four-digit mode 4700 is silent (last three digits are 700)",
              r.returncode == 0 and "chmod" not in r.stderr,
              f"stderr={r.stderr}")
        
        # Non-existent path is silent
        nonexistent = home / "nonexistent"
        # Astra review (iter 2): a symlink to a mode-700 directory must be judged
        # by the target's mode, not the link's own 777.
        link_target = Path(td) / "real-codex"; link_target.mkdir(); link_target.chmod(0o700)
        link = Path(td) / "link-codex"; link.symlink_to(link_target)
        r = _source_vibe_call(env, f'_codex_dir_mode_warning "{link}"')
        check("[codex] symlink to a 0700 dir is silent (stat -L)", r.returncode == 0 and "chmod 700" not in r.stderr, r.stderr)
        link_target.chmod(0o755)
        r = _source_vibe_call(env, f'_codex_dir_mode_warning "{link}"')
        check("[codex] symlink to a 0755 dir warns (stat -L)", "chmod 700" in r.stderr, r.stderr)
        link_target.chmod(0o700)
        r = _source_vibe_call(env, f'_codex_dir_mode_warning "{nonexistent}"')
        check("[codex] non-existent path is silent",
              r.returncode == 0 and not r.stderr,
              f"stderr={r.stderr}")
    
    # SOURCE-TEXT adjacency: check that the banner call is wired correctly.
    # Item 32 (2026-09-12 max review): this whole scanner used to be keyed on
    # exact-spelling substrings, and worse, the `if in_if_block:` / (formerly
    # implicit) `if_end` gates below had no check() on the condition itself -
    # a spelling drift in the launcher's banner block would silently skip
    # every assertion here rather than fail. Matching is now done with
    # regexes tolerant of the whitespace/bracket-style/quote-style variants
    # that are legitimate bash, and every gate is checked before it's used
    # to gate anything.
    vibe_text = VIBE.read_text()
    lines = vibe_text.splitlines()

    # Find the line echoing the codex header.
    _codex_header_re = re.compile(r'codex\s*:\s*/home/node/\.codex\s*\(rw,\s*ChatGPT login\)')
    codex_header_line = None
    for i, line in enumerate(lines):
        if 'echo' in line and _codex_header_re.search(line):
            codex_header_line = i
            break

    check("[codex] launcher has codex header line", codex_header_line is not None, "")

    if codex_header_line is not None:
        # Find the _codex_dir_mode_warning call within 5 lines after the header
        call_found = False
        for i in range(codex_header_line, min(codex_header_line + 6, len(lines))):
            if '_codex_dir_mode_warning "$_codex_banner"' in lines[i]:
                call_found = True
                break

        check("[codex] _codex_dir_mode_warning called within 5 lines of header",
              call_found, "")

        # Check that it's inside the _codex_banner conditional. Bracket style
        # ([ ] vs [[ ]]) and the variable's quoting are both free to vary.
        _codex_if_re = re.compile(r'if\s*\[\[?\s*-n\s+["\']?\$_codex_banner["\']?\s*\]\]?\s*;\s*then')
        in_if_block = False
        if_start = None
        for i in range(0, codex_header_line):
            if _codex_if_re.search(lines[i]):
                in_if_block = True
                if_start = i

        check("[codex] found the '$_codex_banner' if-guard before the header line",
              in_if_block, "")

        if in_if_block:
            # Find the matching fi
            depth = 0
            if_end = None
            for i in range(if_start, len(lines)):
                if _codex_if_re.search(lines[i]):
                    depth += 1
                elif lines[i].strip().startswith('fi'):
                    depth -= 1
                    if depth == 0:
                        if_end = i
                        break

            check("[codex] found the matching 'fi' for the '$_codex_banner' if-guard",
                  if_end is not None, "")

            if if_end is not None:
                call_in_if = False
                for i in range(if_start, if_end + 1):
                    if '_codex_dir_mode_warning "$_codex_banner"' in lines[i]:
                        call_in_if = True
                        break

                check("[codex] _codex_dir_mode_warning inside _codex_banner if block",
                      call_in_if, "")


# ── task_045: host-side Codex opt-in registry (~/.vibe/codex-allow) ──────────
# Independent of checks_01's test_codex_container_plumbing (mount rendering)
# and test_codex_mount_drift (pure comparator, arbitrary strings): these cover
# the registry gate itself (_codex_opted_in / codex_allowed /
# codex_registry_usable), AC7's drift-through-_codex_desired_source case, and
# the `vibe codex allow|deny|list` subcommands against the REAL launcher.
# Every sourced call passes an EXPLICIT HOME to a fixture dir (never the real
# ~/.vibe), following checks_01's existing codex fixtures.

def _codex_git_ws(root, name="workspace"):
    """A throwaway git work tree, same recipe as checks_01's git_ws."""
    ws = root / name
    ws.mkdir()
    for args in (["init", "-q"], ["config", "user.email", "t@users.noreply.github.com"],
                 ["config", "user.name", "T"], ["config", "core.hooksPath", "/dev/null"]):
        run(["git", "-C", str(ws), *args])
    return ws


def _codex_rc_call(home, func_call):
    """Source vibe with HOME=home, run func_call inside `if ... ; then/else`
    (so a non-zero return from the function under test does not itself
    trigger the sourced script's `set -e`), and report RC=0/RC=<n> on stdout.
    Returns the CompletedProcess; stderr carries the function's own ⚠ lines."""
    return _source_vibe_call(
        {"HOME": str(home)},
        f'if {func_call}; then echo "RC=0"; else echo "RC=$?"; fi')


def _codex_docker_stub(bindir, log):
    """A `docker` stub shadowing PATH: logs every invocation's argv to `log`
    (one line per call) and, for `ps`, prints $DOCKER_STUB_PS_OUTPUT (a fake
    container id, or empty for "no container") so _codex_deny's stop path can
    be exercised without a real Docker daemon."""
    bindir.mkdir(parents=True, exist_ok=True)
    stub = bindir / "docker"
    stub.write_text(
        "#!/bin/sh\n"
        f"printf '%s\\n' \"$*\" >> {shlex.quote(str(log))}\n"
        # `ps -aq` = discovery (all containers); `ps -q` = the post-stop
        # verification (running only); `stop` honours DOCKER_STUB_STOP_EXIT;
        # DOCKER_STUB_PS_EXIT makes discovery itself fail (daemon down).
        'if [ "$1" = "ps" ] && [ "${DOCKER_STUB_PS_EXIT:-0}" != "0" ]; then exit "${DOCKER_STUB_PS_EXIT}"; fi\n'
        'if [ "$1" = "ps" ] && [ "$2" = "-aq" ]; then printf \'%s\\n\' "${DOCKER_STUB_PS_OUTPUT:-}"; fi\n'
        'if [ "$1" = "ps" ] && [ "$2" = "-q" ]; then printf \'%s\\n\' "${DOCKER_STUB_PS_RUNNING_OUTPUT:-}"; fi\n'
        'if [ "$1" = "stop" ]; then exit "${DOCKER_STUB_STOP_EXIT:-0}"; fi\n'
        "exit 0\n")
    stub.chmod(0o755)
    return stub


def test_codex_registry_gates():
    """AC1/AC2/AC9: _codex_opted_in's registry gate, and codex_allowed /
    codex_registry_usable directly, across the full precedence matrix."""
    print("\n[codex] ~/.vibe/codex-allow gate matrix (_codex_opted_in, codex_allowed, codex_registry_usable)")
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        home = root / "home"; home.mkdir()
        ws = _codex_git_ws(root)
        marker = ws / ".vibe-allow-codex"
        registry = home / ".vibe" / "codex-allow"

        def set_marker(present):
            if present:
                marker.write_text("")
            elif marker.exists():
                marker.unlink()

        def set_registry(lines):
            registry.parent.mkdir(parents=True, exist_ok=True)
            if registry.exists() or registry.is_symlink():
                registry.unlink()
            if lines is None:
                return
            registry.write_text("".join(line + "\n" for line in lines))
            registry.chmod(0o600)

        def opted_in(path=None):
            return _codex_rc_call(home, f'_codex_opted_in {shlex.quote(str(path or ws))}')

        # Neither marker nor registry: refused silently (nothing to warn about).
        set_marker(False); set_registry(None)
        r = opted_in()
        check("[codex] neither marker nor registry: RC=1, silent",
              r.returncode == 0 and "RC=1" in r.stdout and r.stderr == "", repr(r.stderr))

        # Registry-only: refused silently. No marker means no request was made.
        set_marker(False); set_registry([str(ws)])
        r = opted_in()
        check("[codex] registry-only (no marker): RC=1, silent",
              r.returncode == 0 and "RC=1" in r.stdout and r.stderr == "", repr(r.stderr))

        # Marker-only: refused, ONE ⚠ line naming `vibe codex allow`.
        set_marker(True); set_registry(None)
        r = opted_in()
        check("[codex] marker-only: RC=1, one ⚠ line naming vibe codex allow",
              r.returncode == 0 and "RC=1" in r.stdout and
              r.stderr.count("⚠") == 1 and "vibe codex allow" in r.stderr, r.stderr)

        # Both: opted in.
        set_marker(True); set_registry([str(ws)])
        r = opted_in()
        check("[codex] marker + registry: RC=0",
              r.returncode == 0 and "RC=0" in r.stdout and r.stderr == "", repr(r.stderr))

        # Committed marker + registry: the COMMITTED line fires, not the
        # allow hint — the three marker branches are checked BEFORE the
        # registry, so a malformed request is diagnosed as malformed even
        # when the registry would otherwise have granted it.
        run(["git", "-C", str(ws), "add", "-f", ".vibe-allow-codex"])
        r = opted_in()
        check("[codex] committed marker + registry: COMMITTED line, not the allow hint",
              r.returncode == 0 and "RC=1" in r.stdout and
              "COMMITTED" in r.stderr and "vibe codex allow" not in r.stderr, r.stderr)
        run(["git", "-C", str(ws), "rm", "-q", "--cached", ".vibe-allow-codex"])

        # Non-work-tree marker + registry: the work-tree line fires.
        plain = root / "plain"; plain.mkdir()
        (plain / ".vibe-allow-codex").write_text("")
        set_registry([str(plain)])
        r = opted_in(plain)
        check("[codex] non-work-tree marker + registry: work-tree line",
              r.returncode == 0 and "RC=1" in r.stdout and
              "verifiable git work tree" in r.stderr, r.stderr)

        # Symlinked registry: codex_registry_usable/codex_allowed treat it as
        # ABSENT with exactly one ⚠ line (fail closed) when called directly.
        set_marker(True)
        target = home / "real-file"; target.write_text(str(ws) + "\n")
        set_registry(None)
        registry.symlink_to(target)
        r = _codex_rc_call(home, "codex_registry_usable")
        check("[codex] symlinked registry: codex_registry_usable RC=1, one ⚠ line",
              r.returncode == 0 and "RC=1" in r.stdout and
              r.stderr.count("⚠") == 1 and "symlink" in r.stderr, r.stderr)
        r = _codex_rc_call(home, f"codex_allowed {shlex.quote(str(ws))}")
        check("[codex] symlinked registry: codex_allowed RC=1, one ⚠ line",
              r.returncode == 0 and "RC=1" in r.stdout and
              r.stderr.count("⚠") == 1 and "symlink" in r.stderr, r.stderr)
        r = opted_in()
        check("[codex] symlinked registry + marker: _codex_opted_in RC=1, warns",
              r.returncode == 0 and "RC=1" in r.stdout and "⚠" in r.stderr, r.stderr)
        registry.unlink()

        # Mode-644 registry: same fail-closed treatment, one ⚠ line.
        set_registry([str(ws)])
        registry.chmod(0o644)
        r = _codex_rc_call(home, "codex_registry_usable")
        check("[codex] mode-644 registry: codex_registry_usable RC=1, one ⚠ line",
              r.returncode == 0 and "RC=1" in r.stdout and
              r.stderr.count("⚠") == 1 and "chmod 600" in r.stderr, r.stderr)
        r = opted_in()
        check("[codex] mode-644 registry + marker: _codex_opted_in RC=1, warns",
              r.returncode == 0 and "RC=1" in r.stdout and "⚠" in r.stderr, r.stderr)
        registry.chmod(0o600)

        # Canonicalisation: the registry holds the real (pwd -P) path; a
        # launch from a SYMLINKED path is a different literal string, so
        # grep -qxF does not match it and the launch is refused exactly like
        # an unregistered project (the allow hint, not a distinct message).
        set_registry([str(ws)])
        set_marker(True)
        symlinked_ws = root / "workspace-link"
        symlinked_ws.symlink_to(ws)
        r = opted_in(symlinked_ws)
        check("[codex] canonicalisation: launch from a symlinked path is refused",
              r.returncode == 0 and "RC=1" in r.stdout and "vibe codex allow" in r.stderr, r.stderr)


def test_codex_mount_drift_with_desired_source():
    """AC7: codex_mount_drift fed the OUTPUT of _codex_desired_source (not a
    literal string) sees the registry line's removal/restoration as drift."""
    print("\n[codex] AC7 drift: codex_mount_drift(_codex_desired_source(ws), ...)")
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        home = root / "home"; home.mkdir()
        codex_dir = home / ".codex"; codex_dir.mkdir()
        ws = _codex_git_ws(root)
        (ws / ".vibe-allow-codex").write_text("")
        registry = home / ".vibe" / "codex-allow"
        actual = (f"/home/node/.codex\t{codex_dir}\trw\n"
                  "/home/node/.codex-sqlite\t/var/lib/docker/volumes/vibe-codex-sqlite/_data\trw")

        def drift():
            call = (f'desired="$(_codex_desired_source {shlex.quote(str(ws))})"; '
                    f'printf "%s" "$(codex_mount_drift "$desired" "$(printf %s {shlex.quote(actual)})")"')
            return _source_vibe_call({"HOME": str(home)}, call)

        # Marker present, registry line removed: desired is empty, but the
        # mount is still bound -> drift.
        if registry.exists():
            registry.unlink()
        r = drift()
        check("[codex] AC7: marker present, registry line removed -> drift '1'",
              r.returncode == 0 and r.stdout == "1", f"stdout={r.stdout!r} stderr={r.stderr[:200]!r}")

        # Both present: desired matches the actual bind -> no drift.
        registry.parent.mkdir(parents=True, exist_ok=True)
        registry.write_text(str(ws) + "\n")
        registry.chmod(0o600)
        r = drift()
        check("[codex] AC7: marker + registry both present, matching bind -> no drift",
              r.returncode == 0 and r.stdout == "", f"stdout={r.stdout!r} stderr={r.stderr[:200]!r}")


def test_codex_allow_subcommand():
    """AC3: `vibe codex allow` against the real launcher — idempotent, mode
    600, refuses a non-directory and a non-git path."""
    print("\n[codex] `vibe codex allow` subcommand")
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        home = root / "home"; home.mkdir()
        ws = _codex_git_ws(root)
        env = {**os.environ, "HOME": str(home), "VIBE_CONFIG": f"{home}/no-config"}
        registry = home / ".vibe" / "codex-allow"

        r = run(["bash", str(VIBE), "codex", "allow"], env=env, cwd=ws)
        check("[codex] allow: exit 0, pinned ✓ line, marker reminder",
              r.returncode == 0 and
              f"✓ {ws} allowed to mount the Codex login (~/.vibe/codex-allow)" in r.stdout and
              ".vibe-allow-codex" in r.stdout, r.stdout + r.stderr)
        check("[codex] allow: registry mode 600",
              oct(registry.stat().st_mode)[-3:] == "600", oct(registry.stat().st_mode))
        check("[codex] allow: never creates the marker itself",
              not (ws / ".vibe-allow-codex").exists(), "")

        r2 = run(["bash", str(VIBE), "codex", "allow"], env=env, cwd=ws)
        check("[codex] allow twice: still exit 0",
              r2.returncode == 0, r2.stdout + r2.stderr)
        lines = [l for l in registry.read_text().splitlines() if l]
        check("[codex] allow twice: exactly one line, no duplicate",
              lines == [str(ws)], lines)

        missing = root / "does-not-exist"
        r3 = run(["bash", str(VIBE), "codex", "allow", str(missing)], env=env)
        check("[codex] allow: non-directory path refused, exit 1",
              r3.returncode == 1 and "is not a directory" in r3.stderr, r3.stderr)

        plain = root / "plain-not-git"; plain.mkdir()
        r4 = run(["bash", str(VIBE), "codex", "allow", str(plain)], env=env)
        check("[codex] allow: non-git-work-tree path refused, exit 1",
              r4.returncode == 1 and "not a git work tree" in r4.stderr, r4.stderr)
        check("[codex] allow: refused path never recorded",
              str(plain) not in registry.read_text(), registry.read_text())

        # Astra re-review (iter 3): a directory whose NAME ends in a newline
        # canonicalises, through `$(...)`, to its newline-less sibling — the
        # grant (or a revocation) would land on the wrong project. Both the
        # argument and the canonical result are refused when they carry one.
        before = registry.read_text()
        twin = Path(str(ws) + "\n"); twin.mkdir()
        run(["git", "init", "-q", str(twin)])
        r5 = run(["bash", str(VIBE), "codex", "allow", str(twin)], env=env)
        check("[codex] allow: newline-suffixed twin directory refused, exit 1",
              r5.returncode == 1 and "newline" in r5.stderr, r5.stdout + r5.stderr)
        check("[codex] allow: registry unchanged after the newline refusal",
              registry.read_text() == before, registry.read_text())
        r6 = run(["bash", str(VIBE), "codex", "allow", f"{root}/evil\n{ws}"], env=env)
        check("[codex] allow: embedded-newline argument refused, exit 1, nothing recorded",
              r6.returncode == 1 and registry.read_text() == before, r6.stderr)
        r7 = run(["bash", str(VIBE), "codex", "deny", str(twin)], env=env, input="")
        check("[codex] deny: newline-suffixed twin directory refused, sibling's line kept",
              r7.returncode == 1 and "newline" in r7.stderr and registry.read_text() == before, r7.stdout + r7.stderr)


def test_codex_deny_subcommand():
    """AC4: `vibe codex deny` against the real launcher — removes the line,
    idempotent ('already absent'), refuses a symlinked registry, and stops a
    running container unconditionally when stdin is not a TTY."""
    print("\n[codex] `vibe codex deny` subcommand")
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        home = root / "home"; home.mkdir()
        ws = _codex_git_ws(root)
        registry = home / ".vibe" / "codex-allow"
        registry.parent.mkdir(parents=True, exist_ok=True)
        registry.write_text(str(ws) + "\n")
        registry.chmod(0o600)

        bindir = root / "bin"
        log = root / "docker.log"
        _codex_docker_stub(bindir, log)
        env = {**os.environ, "HOME": str(home), "VIBE_CONFIG": f"{home}/no-config",
               "PATH": str(bindir) + os.pathsep + os.environ["PATH"]}

        # A container "exists" for this workspace (stub ps returns an id).
        # stdin is not a TTY (empty-string input -> DEVNULL per run()'s own
        # discipline), so the stop must run WITHOUT the ask_yes_no prompt.
        deny_env = {**env, "DOCKER_STUB_PS_OUTPUT": "fakecontainerid"}
        r = run(["bash", str(VIBE), "codex", "deny"], env=deny_env, cwd=ws, input="")
        check("[codex] deny: exit 0, pinned ✓ removal line",
              r.returncode == 0 and
              f"✓ {ws} removed from ~/.vibe/codex-allow" in r.stdout, r.stdout + r.stderr)
        check("[codex] deny: line actually removed",
              str(ws) not in (registry.read_text() if registry.exists() else ""), "")
        check("[codex] deny: stdin not a TTY -> stop runs unconditionally, no prompt text",
              "ps -aq --filter label=devcontainer.local_folder=" + str(ws) in log.read_text() and
              "stop fakecontainerid" in log.read_text(), log.read_text())
        check("[codex] deny: never docker rm",
              " rm " not in log.read_text() and not log.read_text().splitlines()[-1].startswith("rm"), log.read_text())

        # Idempotent: removing again says "already absent", still exit 0.
        log.write_text("")
        r2 = run(["bash", str(VIBE), "codex", "deny"], env=env, cwd=ws, input="")
        check("[codex] deny: idempotent, 'already absent', exit 0",
              r2.returncode == 0 and "already absent" in r2.stdout, r2.stdout + r2.stderr)

        # Symlinked registry: refused outright, exit 1, never rewritten.
        target = home / "real-file"; target.write_text(str(ws) + "\n")
        if registry.exists() or registry.is_symlink():
            registry.unlink()
        registry.symlink_to(target)
        r3 = run(["bash", str(VIBE), "codex", "deny"], env=env, cwd=ws, input="")
        check("[codex] deny: symlinked registry refused, exit 1",
              r3.returncode == 1 and "unusable" in r3.stderr, r3.stderr)
        check("[codex] deny: symlinked registry left untouched (still a symlink)",
              registry.is_symlink(), "")

        # Astra review (iter 3): a failed or unverified stop must never be
        # reported as success — the container would still hold the login.
        registry.unlink()
        registry.write_text(str(ws) + "\n"); registry.chmod(0o600)
        log.write_text("")
        r4 = run(["bash", str(VIBE), "codex", "deny"], cwd=ws, input="",
                 env={**deny_env, "DOCKER_STUB_STOP_EXIT": "1"})
        check("[codex] deny: docker stop failure -> exit 1, ⚠ names the container as still holding the login",
              r4.returncode == 1 and "STILL holds" in r4.stderr and "no longer mounted" not in r4.stdout, r4.stdout + r4.stderr)
        registry.write_text(str(ws) + "\n"); registry.chmod(0o600)
        r5 = run(["bash", str(VIBE), "codex", "deny"], cwd=ws, input="",
                 env={**deny_env, "DOCKER_STUB_PS_RUNNING_OUTPUT": "fakecontainerid"})
        check("[codex] deny: container still listed as running after stop -> exit 1, not reported as unmounted",
              r5.returncode == 1 and "could not confirm" in r5.stderr and "no longer mounted" not in r5.stdout, r5.stdout + r5.stderr)
        registry.write_text(str(ws) + "\n"); registry.chmod(0o600)
        r6 = run(["bash", str(VIBE), "codex", "deny"], cwd=ws, input="",
                 env={**deny_env, "DOCKER_STUB_PS_EXIT": "1"})
        check("[codex] deny: docker discovery failure is visible (exit 1, ⚠), registry line still removed",
              r6.returncode == 1 and "docker ps failed" in r6.stderr and str(ws) not in registry.read_text(), r6.stdout + r6.stderr)

        # Astra review (iter 3): the registry is line-based; a path with an
        # embedded newline must never match, be recorded, or be removed.
        registry.write_text(str(ws) + "\n"); registry.chmod(0o600)
        evil = f"{root}/evil\n{ws}"
        r7 = _codex_rc_call(home, f'codex_allowed {shlex.quote(evil)}')
        check("[codex] newline-in-path never matches another project's grant", "RC=1" in r7.stdout, r7.stdout + r7.stderr)
        r8 = _codex_rc_call(home, f'codex_allow_record {shlex.quote(evil)}')
        check("[codex] newline-in-path is refused by codex_allow_record, registry unchanged",
              "RC=1" in r8.stdout and registry.read_text() == str(ws) + "\n", r8.stdout + r8.stderr)
        r9 = _codex_rc_call(home, f'codex_allow_remove {shlex.quote(evil)}')
        check("[codex] newline-in-path is refused by codex_allow_remove, registry unchanged",
              "RC=1" in r9.stdout and registry.read_text() == str(ws) + "\n", r9.stdout + r9.stderr)


def test_codex_list_subcommand():
    """AC5: `vibe codex list` status suffixes and the empty-registry case."""
    print("\n[codex] `vibe codex list` subcommand")
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        home = root / "home"; home.mkdir()
        env = {**os.environ, "HOME": str(home), "VIBE_CONFIG": f"{home}/no-config"}

        r0 = run(["bash", str(VIBE), "codex", "list"], env=env, cwd=home)
        check("[codex] list: empty registry prints (none), exit 0",
              r0.returncode == 0 and r0.stdout.strip() == "(none)", r0.stdout)

        with_marker = _codex_git_ws(root, "with-marker")
        (with_marker / ".vibe-allow-codex").write_text("")
        no_marker = _codex_git_ws(root, "no-marker")
        gone = root / "gone-ws"; gone.mkdir()

        registry = home / ".vibe" / "codex-allow"
        registry.parent.mkdir(parents=True, exist_ok=True)
        registry.write_text(f"{with_marker}\n{no_marker}\n{gone}\n")
        registry.chmod(0o600)
        import shutil
        shutil.rmtree(gone)

        r = run(["bash", str(VIBE), "codex", "list"], env=env, cwd=home)
        check("[codex] list: exit 0", r.returncode == 0, r.stderr)
        check("[codex] list: marker present",
              f"{with_marker} (marker present)" in r.stdout, r.stdout)
        check("[codex] list: no marker – not mounted",
              f"{no_marker} (no marker – not mounted)" in r.stdout, r.stdout)
        check("[codex] list: path missing",
              f"{gone} (path missing)" in r.stdout, r.stdout)


def test_codex_usage_and_help():
    """AC6: `vibe codex` / `vibe codex bogus` print usage on stderr and exit
    1; `vibe --help` names the three subcommands."""
    print("\n[codex] `vibe codex` usage and `vibe --help`")
    with tempfile.TemporaryDirectory() as td:
        home = Path(td) / "home"; home.mkdir()
        env = {**os.environ, "HOME": str(home), "VIBE_CONFIG": f"{home}/no-config"}

        for args in (["codex"], ["codex", "bogus"]):
            r = run(["bash", str(VIBE), *args], env=env, cwd=home)
            check(f"[codex] {' '.join(args)}: usage on stderr, exit 1, no stdout",
                  r.returncode == 1 and
                  "Usage: vibe codex allow|deny|list [path]" in r.stderr and not r.stdout,
                  r.stdout + "|" + r.stderr)

        r = run(["bash", str(VIBE), "--help"], env=env)
        check("[codex] vibe --help mentions vibe codex allow|deny|list",
              "vibe codex allow|deny|list" in r.stdout, r.stdout[:2000])


def test_codex_allow_docs():
    """AC8: README/MANUAL-TESTS/TODO carry the registry's documentation.
    Whitespace-normalised (single spaces) before substring checks so a
    reflow of the source markdown's line wrapping can't break the test."""
    print("\n[codex] AC8 docs: README, MANUAL-TESTS Test 54 step 1, TODO re-filed follow-ups")

    def flat(text):
        return " ".join(text.split())

    readme = README_MD.read_text()
    check("[codex] README names `vibe codex allow`", "`vibe codex allow`" in readme, "")
    check("[codex] README names the registry as the reason a container cannot opt itself in",
          "a container cannot opt itself in" in readme, "")
    readme_flat = flat(readme)
    check("[codex] README describes guided opt-in and its manual recovery prerequisites",
          "1. **Log in**" in readme_flat and
          "2. **Create `.vibe-allow-codex`**" in readme_flat and "Interactive onboarding performs" in readme_flat and
          "3. **`vibe codex allow`**" in readme_flat, "")

    manual = MANUAL_TESTS_MD.read_text()
    m = re.search(r"### Test 54:.*?(?=\n### Test \d+:|\Z)", manual, re.DOTALL)
    check("[codex] MANUAL-TESTS.md has a Test 54 section", m is not None, "")
    test54_flat = flat(m.group(0)) if m else ""
    step1_flat = flat(m.group(0).split("\n2.", 1)[0]) if m else ""
    check("[codex] Test 54 step 1 mentions `vibe codex allow`",
          "vibe codex allow" in step1_flat, step1_flat[:400])
    check("[codex] Test 54 negative case (d): marker present but not allowed on this machine",
          "(d) the marker present but the project NOT allowed on this machine" in test54_flat, "")
    check("[codex] Test 54 case (d) expects NO mount and exactly ONE warning naming vibe codex allow",
          "exactly ONE warning line, naming `vibe codex allow`" in test54_flat, "")

    # TODO.md is the maintainer's private backlog: absent from a public clone.
    todo_path = REPO / "TODO.md"
    if todo_path.exists():
        todo = todo_path.read_text()
        check("[codex] TODO.md closes the registry clause of the container-writable-filesystem entry",
              "SHIPPED (task_045, CHANGELOG)" in todo, "")
        check("[codex] TODO.md re-files the three still-open guard-gated follow-ups",
              "auth.json" in todo and "/learnings" in todo and "/zotero" in todo and
              "/repos/*/.vibe-allow-codex" in todo, "")


# ── task_052 AC6: delegate usage ledger ─────────────────────────────────────
# One JSONL line per MODEL-INVOKING process (codex exec / claude -p) — never
# for the --version/login probes, never for a refusal that spawned no vendor
# process. Each case below gets a FRESH _delegate_fixture so the file's
# absence/presence and exact line count can be asserted without tracking an
# offset across unrelated calls in the same workspace.

_LEDGER_KEYS = {"ts", "op", "runtime", "model", "served_models", "role",
                "billing", "usage", "ok", "error"}


def _ledger_path(workspace):
    return workspace / ".vibe" / "delegate-usage.jsonl"


def _ledger_lines(workspace):
    path = _ledger_path(workspace)
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line]


def test_delegate_ledger_success_shapes():
    print("\n[ledger] AC2: one line per model-invoking call, exact key set, ok:true")
    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        r, calls = _delegate_call(workspace, home, env, ["ask", "astra"])
        check("[ledger] ask astra succeeds", r.returncode == 0, r.stderr)
        lines = _ledger_lines(workspace)
        check("[ledger] ask astra: exactly one ledger line", len(lines) == 1, str(lines))
        if lines:
            entry = lines[0]
            check("[ledger] ask astra: exact AC2 key set",
                  set(entry.keys()) == _LEDGER_KEYS, str(sorted(entry.keys())))
            check("[ledger] ask astra: op/runtime/model/ok/role/served_models/billing",
                  entry["op"] == "ask" and entry["runtime"] == "codex" and
                  entry["model"] == "gpt-6-astra" and entry["ok"] is True and
                  entry["error"] is None and entry["role"] is None and
                  entry["served_models"] is None and entry["billing"] == "subscription",
                  str(entry))
            check("[ledger] ask astra: usage present and non-null", entry["usage"] is not None, str(entry))

    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        r, calls = _delegate_call(workspace, home, env, ["ask", "haiku"])
        check("[ledger] ask haiku succeeds", r.returncode == 0, r.stderr)
        lines = _ledger_lines(workspace)
        check("[ledger] ask haiku: exactly one ledger line", len(lines) == 1, str(lines))
        if lines:
            entry = lines[0]
            check("[ledger] ask haiku: exact AC2 key set",
                  set(entry.keys()) == _LEDGER_KEYS, str(sorted(entry.keys())))
            check("[ledger] ask haiku: runtime claude-p, model haiku, ok true",
                  entry["runtime"] == "claude-p" and entry["model"] == "haiku" and
                  entry["ok"] is True and entry["error"] is None, str(entry))
            check("[ledger] ask haiku: served_models non-null", entry["served_models"] is not None, str(entry))

    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        r, calls = _delegate_call(workspace, home, env,
            ["role", "planner", "--model", "haiku", "--cwd", str(workspace)])
        check("[ledger] role planner/haiku succeeds", r.returncode == 0, r.stderr)
        lines = _ledger_lines(workspace)
        check("[ledger] role: exactly one ledger line", len(lines) == 1, str(lines))
        if lines:
            entry = lines[0]
            check("[ledger] role: exact AC2 key set",
                  set(entry.keys()) == _LEDGER_KEYS, str(sorted(entry.keys())))
            check("[ledger] role: op/role/billing recorded, ok true",
                  entry["op"] == "role" and entry["role"] == "planner" and
                  entry["billing"] is not None and entry["ok"] is True, str(entry))


def test_delegate_role_billing_and_served_models():
    print("\n[delegate] role stdout JSON carries billing and served_models (task_052 AC2)")
    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        r, calls = _delegate_call(workspace, home, env,
            ["role", "planner", "--model", "astra", "--cwd", str(workspace)],
            {"answer": {"report": "the plan", "status": "done"}})
        check("[delegate] role astra succeeds", r.returncode == 0, r.stderr)
        if r.returncode == 0:
            result = json.loads(r.stdout)
            check("[delegate] role astra: billing subscription, served_models null",
                  result.get("billing") == "subscription" and result.get("served_models") is None, r.stdout)

    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        claude_fixture = {"response": {"type": "result", "subtype": "success", "is_error": False,
            "result": "Reviewed everything.\nSTATUS: done", "modelUsage": {"served-fixture": {}},
            "usage": {"input_tokens": 100, "cache_creation_input_tokens": 20000,
                      "cache_read_input_tokens": 7000, "output_tokens": 30,
                      "cache_creation": {"ephemeral_5m_input_tokens": 40}}}}
        r, calls = _delegate_call(workspace, home, env,
            ["role", "reviewer", "--model", "haiku", "--cwd", str(workspace)], claude_fixture)
        check("[delegate] role claude succeeds", r.returncode == 0, r.stderr)
        if r.returncode == 0:
            result = json.loads(r.stdout)
            check("[delegate] role claude: billing present, served_models non-null",
                  result.get("billing") == "subscription" and result.get("served_models") is not None, r.stdout)


def test_delegate_ledger_refusals_append_nothing():
    print("\n[ledger] AC2: a refusal that spawns no model-invoking process appends nothing")
    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        r, calls = _delegate_call(workspace, home, env, ["ask", "unknown"])
        check("[ledger] unknown model refused, no vendor calls", r.returncode != 0 and not calls, r.stderr)
        check("[ledger] unknown model: no ledger file written", not _ledger_path(workspace).exists(), "")

    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        (workspace / ".vibe" / "review-slots").write_text("codex=off\n")
        r, calls = _delegate_call(workspace, home, env, ["ask", "astra"])
        check("[ledger] codex=off refused, no vendor calls", r.returncode != 0 and not calls, r.stderr)
        check("[ledger] codex=off: no ledger file written", not _ledger_path(workspace).exists(), "")

    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        r, calls = _delegate_call(workspace, home, env, ["ask", "astra"], {"login_exit": 1})
        check("[ledger] login probe failure: refused, only the two probes ran",
              r.returncode != 0 and len(calls) == 2, str(calls))
        check("[ledger] login probe failure: no ledger file written", not _ledger_path(workspace).exists(), "")


def test_delegate_ledger_failure_shapes():
    print("\n[ledger] AC2: a failed model-invoking call still logs ok:false with the right usage")
    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        r, calls = _delegate_call(workspace, home, env, ["ask", "astra"], {"answer": "prose"})
        check("[ledger] schema-invalid reply after a completed turn: the call itself fails",
              r.returncode != 0 and not r.stdout, r.stdout)
        lines = _ledger_lines(workspace)
        check("[ledger] schema-invalid reply: exactly one ledger line", len(lines) == 1, str(lines))
        if lines:
            entry = lines[0]
            check("[ledger] schema-invalid reply: ok false, NON-null usage, error present",
                  entry["ok"] is False and entry["usage"] is not None and bool(entry["error"]), str(entry))

    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        r, calls = _delegate_call(workspace, home, env, ["ask", "astra"], {"exit": 1})
        check("[ledger] process exit 1: the call itself fails", r.returncode != 0 and not r.stdout, r.stdout)
        lines = _ledger_lines(workspace)
        check("[ledger] process exit 1: exactly one ledger line", len(lines) == 1, str(lines))
        if lines:
            entry = lines[0]
            check("[ledger] process exit 1: ok false, usage null, error present",
                  entry["ok"] is False and entry["usage"] is None and bool(entry["error"]), str(entry))


def test_delegate_ledger_no_payload_or_ids():
    print("\n[ledger] AC2: never the payload literal, never thread_id/session_id")
    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        marker = "UNIQUE_PAYLOAD_MARKER_7f3c9a"
        r, calls = _delegate_call(workspace, home, env, ["ask", "haiku"], payload=f"Task\n{marker}\n")
        check("[ledger] ask haiku with marker payload succeeds", r.returncode == 0, r.stderr)
        raw = _ledger_path(workspace).read_text()
        check("[ledger] payload literal absent from the ledger", marker not in raw, raw)
        check("[ledger] thread_id/session_id never appear in the ledger",
              "thread_id" not in raw and "session_id" not in raw, raw)


def test_delegate_ledger_fs_safety():
    print("\n[ledger] AC1/AC3: modes, auto-create, symlink refusal, outside-work-tree refusal")
    import shutil
    import stat as statmod

    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        shutil.rmtree(workspace / ".vibe", ignore_errors=True)
        r, calls = _delegate_call(workspace, home, env, ["ask", "haiku"])
        check("[ledger] ask haiku succeeds after .vibe/ removed", r.returncode == 0, r.stderr)
        vibe_dir = workspace / ".vibe"
        check("[ledger] .vibe/ auto-created", vibe_dir.is_dir(), "")
        check("[ledger] .vibe/ mode 0700", statmod.S_IMODE(vibe_dir.stat().st_mode) == 0o700,
              oct(vibe_dir.stat().st_mode))
        path = _ledger_path(workspace)
        check("[ledger] ledger file created", path.is_file(), "")
        check("[ledger] ledger file mode 0600", statmod.S_IMODE(path.stat().st_mode) == 0o600,
              oct(path.stat().st_mode))

    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        target = home / "does-not-exist.jsonl"
        _ledger_path(workspace).symlink_to(target)
        r, calls = _delegate_call(workspace, home, env, ["ask", "haiku"])
        check("[ledger] symlinked ledger: the call still succeeds",
              r.returncode == 0 and len(calls) == 1, r.stderr)
        check("[ledger] symlinked ledger: one stderr note naming the symlink",
              r.stderr.count("symlink") == 1, r.stderr)
        check("[ledger] symlinked ledger: still a symlink, target never created",
              _ledger_path(workspace).is_symlink() and not target.exists(), "")

    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        r, calls = _delegate_call(workspace, home, env, ["ask", "haiku"], cwd=home)
        check("[ledger] invocation outside a work tree: ask haiku still exits 0",
              r.returncode == 0 and len(calls) == 1, r.stderr)
        check("[ledger] outside a work tree: one stderr note naming the git work tree requirement",
              r.stderr.count("git work tree") == 1, r.stderr)
        check("[ledger] outside a work tree: no ledger written in the workspace",
              not _ledger_path(workspace).exists(), "")
        check("[ledger] outside a work tree: no ledger written under HOME either",
              not (home / ".vibe" / "delegate-usage.jsonl").exists(), "")


def test_delegate_ledger_docs_and_gitignore():
    print("\n[ledger] AC1/AC4/AC5: gitignore, install script, budget.md, ask/review/README, plan §3")
    gitignore = (REPO / ".gitignore").read_text()
    check("[ledger] .gitignore has the blanket .vibe/ rule (nothing new added for the ledger)",
          re.search(r"(?m)^\.vibe/\s*$", gitignore) is not None, "")

    install = (REPO / "devcontainer" / "install-claude-extras.sh").read_text()
    check("[ledger] install-claude-extras.sh managed block has the blanket .vibe/ rule",
          re.search(r'echo\s+"\.vibe/"', install) is not None, "")

    budget = (REPO / "devcontainer" / "commands" / "budget.md").read_text()
    check("[ledger] budget.md has the Delegated calls heading naming the ledger path",
          "Delegated calls" in budget and "delegate-usage.jsonl" in budget, "")
    check("[ledger] budget.md has both line templates",
          "Astra (codex exec):" in budget and "claude -p (delegated):" in budget, "")
    check("[ledger] budget.md gives a jq one-liner", "jq -s" in budget, "")

    ask_md = (REPO / "devcontainer" / "commands" / "ask.md").read_text()
    review_md = (REPO / "devcontainer" / "commands" / "review.md").read_text()
    readme = README_MD.read_text()
    check("[ledger] ask.md mentions delegate-usage.jsonl", "delegate-usage.jsonl" in ask_md, "")
    check("[ledger] review.md mentions delegate-usage.jsonl", "delegate-usage.jsonl" in review_md, "")
    check("[ledger] README mentions delegate-usage.jsonl", "delegate-usage.jsonl" in readme, "")

    plan = (REPO / "docs" / "codex-integration-plan.md").read_text()
    check("[ledger] codex-integration-plan.md § 3 item 9 marked delivered",
          re.search(r"\|\s*9\s*\|\s*\*\*DELIVERED", plan) is not None, "")


def test_delegate_ledger_astra_review_hardening():
    """Astra's review of task_052 (2026-09-11): the ledger never records an
    exception message (it could carry a scratch path), never follows a
    symlinked .vibe/ directory, never blocks on a FIFO planted under its name,
    and never copies a non-numeric usage sub-field."""
    print("\n[ledger] Astra hardening: error categories, symlinked dir, FIFO, usage sub-field")
    import os as _os
    import shutil
    categories = {"process_failed", "unsuccessful_turn", "no_completion", "invalid_usage", "invalid_reply", "error"}

    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        r, _ = _delegate_call(workspace, home, env, ["ask", "astra"], {"answer": "prose"})
        lines = _ledger_lines(workspace)
        check("[ledger] schema-invalid reply -> error is the fixed category invalid_reply",
              r.returncode != 0 and lines and lines[-1]["error"] == "invalid_reply", str(lines[-1:]))
        raw = _ledger_path(workspace).read_text()
        check("[ledger] no scratch path or 'vibe-delegate-' temp name in the ledger",
              "vibe-delegate-" not in raw and "/tmp/" not in raw, raw[-300:])
        r, _ = _delegate_call(workspace, home, env, ["ask", "astra"], {"exit": 1})
        lines = _ledger_lines(workspace)
        check("[ledger] process exit 1 -> error is process_failed",
              lines[-1]["error"] == "process_failed", str(lines[-1]))
        check("[ledger] every recorded error is one of the fixed categories",
              all(l["error"] in categories for l in lines if l["error"] is not None), str([l["error"] for l in lines]))

    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        shutil.rmtree(workspace / ".vibe", ignore_errors=True)
        elsewhere = home / "elsewhere"; elsewhere.mkdir()
        (workspace / ".vibe").symlink_to(elsewhere)
        r, _ = _delegate_call(workspace, home, env, ["ask", "haiku"])
        check("[ledger] symlinked .vibe/ dir: call still exits 0", r.returncode == 0, r.stderr)
        check("[ledger] symlinked .vibe/ dir: refused with one stderr note, nothing written elsewhere",
              "symlink" in r.stderr and not (elsewhere / "delegate-usage.jsonl").exists(), r.stderr)

    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        fifo = _ledger_path(workspace)
        _os.mkfifo(fifo)
        r, _ = _delegate_call(workspace, home, env, ["ask", "haiku"])
        check("[ledger] FIFO planted as the ledger: call completes with exit 0 (never blocks)",
              r.returncode == 0, r.stderr)
        check("[ledger] FIFO planted as the ledger: refused with a stderr note",
              "not a regular file" in r.stderr or "could not write usage ledger" in r.stderr, r.stderr)

    with tempfile.TemporaryDirectory() as td:
        workspace, home, env = _delegate_fixture(Path(td))
        poisoned = {"response": {"type": "result", "subtype": "success", "is_error": False,
            "result": "Claude answer", "modelUsage": {"served-fixture": {}},
            "usage": {"input_tokens": 100, "cache_creation_input_tokens": 20000,
                "cache_read_input_tokens": 7000, "output_tokens": 30,
                "cache_creation": {"ephemeral_5m_input_tokens": "SECRET prompt text /tmp/x"}}}}
        r, _ = _delegate_call(workspace, home, env, ["ask", "haiku"], poisoned)
        out = json.loads(r.stdout)
        lines = _ledger_lines(workspace)
        # Astra re-review: the directory race is narrowed by re-verifying the
        # directory and file identity AFTER the open, before the single write.
        src = DELEGATE.read_text()
        check("[ledger] post-open identity re-check present (dir inode, non-symlink, file dev/ino vs the descriptor)",
              "const dirAfter = lstatSync(dir)" in src and "dirAfter.ino !== dirStat.ino" in src and
              "pathAfter.ino !== opened.ino" in src and "O_NOFOLLOW" in src and "O_NONBLOCK" in src, "")
        check("[ledger] non-numeric ephemeral usage sub-field becomes null in stdout and the ledger",
              r.returncode == 0 and out["usage"]["ephemeral_5m_input_tokens"] is None and
              lines[-1]["usage"]["ephemeral_5m_input_tokens"] is None and "SECRET" not in _ledger_path(workspace).read_text(),
              r.stdout[-200:])
