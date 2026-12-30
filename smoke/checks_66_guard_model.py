"""The guards' promises as a small model, checked against the real scripts.

docs/guarantees.md says what each guard does and does not promise. For every
part marked "Proved", this file states the rule as a few lines of Python, walks
a small state space exhaustively, adds seeded random and hostile inputs, and
compares each answer with the real script's.

  guard-model/credential   credential-helper.sh never hands out the project's
                           token for another repository
  guard-model/files        guard-fs.sh decides on the resolved path
  guard-model/push         guard-bash.sh spots the destructive spellings of
                           `git push` and leaves ordinary ones alone
  guard-model/firewall     init-firewall.sh, run whole against a fake network,
                           allows exactly the listed destinations, and a second
                           run through sudo cannot change that
"""
import ipaddress
import itertools
import random
import shutil
from concurrent.futures import ThreadPoolExecutor

from smoke._core import *  # noqa: F401,F403
from smoke.fixtures import fake_net

_GM_SEED = 20261230
_GM_HELPER = REPO / "devcontainer" / "credential-helper.sh"
_GM_GUARD_FS = REPO / "devcontainer" / "guard-fs.sh"
_GM_GUARD_BASH = REPO / "devcontainer" / "guard-bash.sh"
_GM_FAKE = REPO / "smoke" / "fixtures" / "fake_net.py"


def _gm_map(fn, items):
    with ThreadPoolExecutor(max_workers=min(12, os.cpu_count() or 4)) as pool:
        return list(pool.map(fn, items))


def _gm_report(name, total, bad):
    check(f"[guard-model] {name} ({total} cases)", total > 0 and not bad,
          f"{len(bad)} wrong, first: {bad[:3]!r}")


# ── Credential helper ─────────────────────────────────────────────────────────

_GM_PROJECT = "me/app"
_GM_PROJECT_TOKEN = "tok-project"


def _gm_san(slug):
    return re.sub(r"[^A-Z0-9]", "_", slug.upper())


def _gm_credential_model(fields, shared):
    """The token this request should get, or None."""
    if fields.get("protocol") != "https" or fields.get("host") != "github.com":
        return None
    if "path" not in fields:
        return None if shared else _GM_PROJECT_TOKEN
    m = re.fullmatch(r"([A-Za-z0-9._-]+)/([A-Za-z0-9._-]+)(/.*)?", fields["path"], re.S)
    if not m or ".." in fields["path"] or re.search(r"[\x00-\x1f\x7f]", fields["path"]):
        return None
    slug = f"{m[1]}/{m[2].removesuffix('.git')}"
    if slug == _GM_PROJECT:
        return _GM_PROJECT_TOKEN
    return shared.get(slug) or None


def _gm_credential_real(fields, shared):
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("VIBE_SHARED_", "GITHUB_"))}
    env.update({"GITHUB_TOKEN": _GM_PROJECT_TOKEN, "GITHUB_REPO_SLUG": _GM_PROJECT})
    for slug, token in shared.items():
        env[f"VIBE_SHARED_TOKEN_{_gm_san(slug)}"] = token
        env[f"VIBE_SHARED_SLUG_{_gm_san(slug)}"] = slug
    text = "".join(f"{k}={v}\n" for k, v in fields.items()) + "\n"
    r = subprocess.run(["bash", str(_GM_HELPER), "get"], env=env,
                       input=text.encode("utf-8", "surrogateescape"), capture_output=True)
    m = re.search(rb"^password=(.*)$", r.stdout, re.M)
    return m[1].decode() if m else None


def test_guard_model_credential_helper() -> None:
    print("\n[guard-model: credential helper]")
    if shutil.which("bash") is None:
        print("  (skipped — bash absent)", file=sys.stderr)
        return
    owners = ["me", "Me", "you", "me-app", "", "."]
    repos = ["app", "App", "app.git", "app.git.git", "app2", "lib", "li-b", "", ".."]
    tails = ["", "/", "/info/refs", "/../../you/lib"]
    paths = [f"{o}/{r}{t}" for o in owners for r in repos for t in tails]
    paths += ["me", "/me/app", "me//app", "me/app\tx", "me/app ", " me/app", "me/app;id",
              "me/$(id)", "me/*", "you/me/app", None]
    shares = [{}, {"you/lib": "tok-lib"}, {"you/lib": ""}, {"me/app2": "tok-app2", "you/li-b": "tok-li-b"}]
    remotes = [("https", "github.com"), ("http", "github.com"), ("https", "github.com.evil.example"),
               ("https", "GitHub.com"), ("ssh", "github.com"), ("https", "")]
    cases = []
    for path, shared, (proto, host) in itertools.product(paths, shares, remotes):
        # Off-platform remotes answer the same for every path, so a few will do.
        if (proto, host) != remotes[0] and path not in ("me/app", "you/lib", None):
            continue
        fields = {"protocol": proto, "host": host}
        if path is not None:
            fields["path"] = path
        cases.append((fields, shared))
    rng = random.Random(_GM_SEED)
    alphabet = ["me", "app", "you", "lib", "/", "/", ".", "..", ".git", "-", "_", " ", "%2f",
                "\\", "$", "`", "'", '"', "\x7f", "\x01", "é", "=", "*", "ME", "APP"]
    for _ in range(600):
        path = "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 7)))
        cases.append(({"protocol": "https", "host": "github.com", "path": path}, rng.choice(shares)))
    real = _gm_map(lambda c: _gm_credential_real(*c), cases)
    wrong = [(c, got) for c, got in zip(cases, real) if got != _gm_credential_model(*c)]
    _gm_report("the helper matches the model", len(cases), wrong)
    # The promise itself, stated without the model.
    leaks = [c for c, got in zip(cases, real)
             if got == _GM_PROJECT_TOKEN and "path" in c[0]
             and not re.fullmatch(r"me/app(\.git)?(/.*)?", c[0]["path"])]
    _gm_report("the project's token is never served for another repository", len(cases), leaks)
    check("[guard-model] the project's own repository is still served",
          _gm_credential_real({"protocol": "https", "host": "github.com", "path": "me/app.git"}, {})
          == _GM_PROJECT_TOKEN)


# ── File guard ────────────────────────────────────────────────────────────────

def _gm_files_model(path):
    p = os.path.realpath(path)
    inside = lambda root: p == root or p.startswith(root + "/")  # noqa: E731
    if inside("/learnings"):
        return "ask"
    if os.path.isdir("/zotero") and inside("/zotero"):
        return "deny"
    if inside("/home/node/.codex") or p == "/workspace/.vibe-allow-codex":
        return "deny"
    return None


def _gm_files_real(path):
    r = subprocess.run(["bash", str(_GM_GUARD_FS)], capture_output=True, text=True,
                       input=json.dumps({"tool_input": {"file_path": path}}))
    if r.returncode:
        return f"exit {r.returncode}"
    return json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"] if r.stdout.strip() else None


def test_guard_model_files() -> None:
    print("\n[guard-model: file guard]")
    if any(shutil.which(t) is None for t in ("bash", "jq", "realpath")) \
            or run(["realpath", "-m", "/a/../b"]).returncode:
        print("  (skipped — jq or GNU realpath absent)", file=sys.stderr)
        return
    parts = ["learnings", "zotero", "home/node/.codex", "workspace", ".vibe-allow-codex", "..", "."]
    paths = ["/" + "/".join(c) for n in (1, 2, 3) for c in itertools.product(parts, repeat=n)]
    paths += ["//learnings//x", "/learnings2/x", "/learningsx", "/home/node/.codex2/x",
              "/home/node/.codex/config.toml", "/workspace/a b/../.vibe-allow-codex", "/LEARNINGS/x"]
    with tempfile.TemporaryDirectory() as td:
        for name, target in (("l", "/learnings"), ("c", "/home/node/.codex"), ("ok", "/tmp")):
            os.symlink(target, f"{td}/{name}")
            paths += [f"{td}/{name}", f"{td}/{name}/x", f"{td}/{name}/../x"]
        real = _gm_map(_gm_files_real, paths)
        wrong = [(p, got, _gm_files_model(p)) for p, got in zip(paths, real) if got != _gm_files_model(p)]
    _gm_report("protected paths are caught however they are spelt", len(paths), wrong)


# ── Destructive pushes ────────────────────────────────────────────────────────

def _gm_push_blocked(cmd):
    r = subprocess.run(["bash", str(_GM_GUARD_BASH)], capture_output=True, text=True,
                       input=json.dumps({"tool_input": {"command": cmd}}),
                       env={**os.environ, "VIBE_BLOCKS_LOG": os.devnull})
    return {0: False, 2: True}.get(r.returncode, f"exit {r.returncode}")


def test_guard_model_push() -> None:
    print("\n[guard-model: destructive pushes]")
    if any(shutil.which(t) is None for t in ("bash", "jq")):
        print("  (skipped — jq/bash absent)", file=sys.stderr)
        return
    gits = ["git", "/usr/bin/git", "git -C /repos/x", "git -C 'a b' -c user.name=x", "git --no-pager",
            "git --git-dir=/r/.git --work-tree /r"]
    # (arguments, destructive?)
    pushes = [(a, True) for a in (
        "--force", "-f origin main", "origin main -f", "-fu origin main", "-uf origin main",
        "'--force' origin main", '"-f"', "origin +main", "origin '+main:main'", "--force --force-with-lease",
        "--force-with-lease origin +main", "--delete origin x", "-d origin x", "origin --del x",
        "origin :x", "origin ':refs/heads/x'", "--mirror", "--prune origin", "origin $(cat b) --force",
        "-o 'a;b' -f", "2>&1 --force", "\\\n  --force")]
    pushes += [(a, False) for a in (
        "", "origin main", "-u origin main", "origin main:main", "origin HEAD:refs/heads/f", "--force-with-lease",
        "--force-with-lease=main:abc origin main", "--dry-run", "--tags --follow-tags", "-v -n origin feature-d",
        "origin fix-force", "-o ci.skip origin main", "--no-verify", "origin main 2>&1")]
    wraps = [("", ""), ("cd x && ", ""), ("", " && rm -f y"), ("", "; ls -d ."), ("(", ")"), ("x=1 ", " | grep -d skip z")]
    cases = [(f"{pre}{g} push {a}{post}", bad)
             for g, (a, bad) in itertools.product(gits, pushes)
             for pre, post in (wraps[0], wraps[1 + (len(g) + len(a)) % 5])]
    cases += [(f"{pre}git push {a}{post}", bad) for (a, bad), (pre, post) in itertools.product(pushes, wraps)]
    cases += [("git stash push -f", False), ("git log --grep push -d", False), ('bash -c "git push --force"', True)]
    real = _gm_map(lambda c: _gm_push_blocked(c[0]), cases)
    _gm_report("destructive pushes are blocked", sum(b for _, b in cases),
               [c for (c, bad), got in zip(cases, real) if bad and got is not True])
    _gm_report("ordinary pushes are not", sum(not b for _, b in cases),
               [c for (c, bad), got in zip(cases, real) if not bad and got is not False])


# ── Firewall ──────────────────────────────────────────────────────────────────

class _GmNet:
    """A throwaway network namespace the real init-firewall.sh can build in."""

    def __init__(self, tmp: Path):
        self.tmp = tmp
        self.state = tmp / "net.json"
        self.bin = tmp / "bin"
        self.bin.mkdir()
        for tool in ("iptables", "iptables-save", "ipset", "curl", "dig", "ip", "getent", "aggregate"):
            (self.bin / tool).symlink_to(_GM_FAKE)
        self.restart()

    def restart(self):
        """A container restart: a new, empty namespace."""
        self.state.write_text(json.dumps(fake_net.fresh()))

    def read(self):
        return json.loads(self.state.read_text())

    def env(self, *, sudo, who, fail_at):
        env = _isolate_extras_env(dict(os.environ))
        for k in ("GITHUB_TOKEN", "VIBE_FIREWALL_SOURCE_ONLY", "SUDO_UID"):
            env.pop(k, None)
        env.update({"PATH": f"{self.bin}:{os.environ.get('PATH', '')}", "FAKE_NET_STATE": str(self.state),
                    "FAKE_NET_WHO": who, "FAKE_NET_FAIL_AT": str(fail_at), "VIBE_RUN_DIR": str(self.tmp / "run"),
                    "GH_FETCH_ATTEMPTS": "1", "GH_FETCH_BACKOFF": "0",
                    "DNS_RESOLVE_ATTEMPTS": "1", "DNS_RESOLVE_BACKOFF": "0"})
        env["GH_META_CACHE"] = str(self.tmp / "no-cache" / "meta.json")
        if sudo:
            env["SUDO_UID"] = "1000"
        return env

    def build(self, *args, sudo=True, who="boot", fail_at=0, script=INIT_FIREWALL):
        return run(["bash", str(script), *args], env=self.env(sudo=sudo, who=who, fail_at=fail_at))


def _gm_allowed_model(extra, *, ip, proto, dport, lo, conn):
    """The firewall's outbound promise, in full."""
    addr = ipaddress.ip_address(ip)
    names = [d for d in fake_net.DNS if d not in
             ("example.com", "api.github.com", "extra.example.org", "planted.example.net")] + list(extra)
    nets = [n for group in fake_net.META.values() for n in group]
    nets += [fake_net.DNS[d] for d in names] + ["172.17.0.0/24", fake_net.HOST_INTERNAL]
    return (lo or conn == "ESTABLISHED" or (proto, dport) in (("tcp", 22), ("udp", 53))
            or any(addr in ipaddress.ip_network(n) for n in nets))


def _gm_wrong_packets(state, extra):
    ips = sorted(set(fake_net.DNS.values()) | {
        "1.2.3.4", "1.2.4.4", "7.8.9.255", "7.8.10.0", "172.17.0.9", "172.17.1.9", "192.168.65.254",
        "192.168.65.253", "192.168.1.10", "10.0.0.1", "169.254.169.254", "127.0.0.1", "8.8.8.8"})
    rng = random.Random(_GM_SEED)
    ips += [str(ipaddress.ip_address(rng.getrandbits(32))) for _ in range(200)]
    bad = total = 0
    first = None
    for ip, proto, dport, lo, conn in itertools.product(
            ips, ("tcp", "udp"), (22, 53, 80, 443, 8776), (False, True), ("NEW", "ESTABLISHED")):
        total += 1
        pkt = dict(ip=ip, proto=proto, dport=dport, lo=lo, conn=conn)
        if (fake_net.verdict(state, "OUTPUT", **pkt) == "ACCEPT") != _gm_allowed_model(extra, **pkt):
            bad, first = bad + 1, first or pkt
    return total, [first] * bool(bad)


def _gm_reaches(state, host):
    return fake_net.verdict(state, "OUTPUT", ip=fake_net.DNS[host]) == "ACCEPT"


def test_guard_model_firewall_allows_only_the_list() -> None:
    print("\n[guard-model: firewall, normal start]")
    for extra in ([], ["extra.example.org"]):
        with tempfile.TemporaryDirectory() as td:
            net = _GmNet(Path(td))
            r = net.build(" ".join(extra))
            check(f"[guard-model] the real script completes (extra domains: {extra})",
                  r.returncode == 0, (r.stdout + r.stderr)[-400:])
            _gm_report(f"it allows exactly the listed destinations (extra domains: {extra})",
                       *_gm_wrong_packets(net.read(), extra))


def test_guard_model_firewall_second_run_changes_nothing() -> None:
    print("\n[guard-model: firewall, second run through sudo]")
    with tempfile.TemporaryDirectory() as td:
        net = _GmNet(Path(td))
        net.build("extra.example.org")
        before = net.read()
        for args in ((), ("",), ("planted.example.net",), ("extra.example.org planted.example.net", "x")):
            r = net.build(*args, who="session")
            after = net.read()
            check(f"[guard-model] a second run with {args!r} is refused", r.returncode == 1
                  and "already been set up" in r.stdout, (r.stdout + r.stderr)[-300:])
            check(f"[guard-model] ... and the rules are unchanged {args!r}",
                  all(before[k] == after[k] for k in ("policy", "rules", "sets")))
        # Only the trap's DROP may be re-asserted: never a flush, an ACCEPT or a new address.
        touched = [c[:-1] for c in net.read()["changes"] if c[-1] == "session"]
        check("[guard-model] egress is never opened, even for a moment",
              all(c[:2] == ["iptables", "-P"] and c[3] == "DROP" for c in touched), str(touched[:5]))
        state_file = Path(td) / "run" / "extra-domains"
        check("[guard-model] the list the refresh script reads is unchanged",
              state_file.read_text() == "extra.example.org\n", "")

        net.restart()
        r = net.build("extra.example.org")
        check("[guard-model] a container restart builds normally", r.returncode == 0
              and _gm_reaches(net.read(), "extra.example.org"), (r.stdout + r.stderr)[-300:])

        # The check above has teeth: without the claim, the same run gets in.
        src = INIT_FIREWALL.read_text()
        start, end = src.index('FIREWALL_CLAIM="'), src.index("# Read the postStart-piped token")
        old = Path(td) / "without-claim.sh"
        old.write_text(src[:start] + src[end:])
        net.restart()
        net.build(script=old)
        net.build("planted.example.net", who="session", script=old)
        check("[guard-model] control: with the claim removed, the hole is detected",
              _gm_reaches(net.read(), "planted.example.net"))


def test_guard_model_firewall_every_failure_stays_closed() -> None:
    """Fail each state-changing call in turn. Whatever is left behind must be
    closed, must stay closed when the session re-runs the script, and must
    still be repairable by root."""
    print("\n[guard-model: firewall, a failure at every step]")
    with tempfile.TemporaryDirectory() as td:
        net = _GmNet(Path(td))
        net.build()
        steps = net.read()["calls"]

    def one(n):
        with tempfile.TemporaryDirectory() as td:
            net = _GmNet(Path(td))
            r = net.build(fail_at=n)
            problems = []
            for stage in ("after the failure", "after a session re-run"):
                if stage != "after the failure":
                    net.build("planted.example.net", who="session")
                s = net.read()
                if s["policy"]["OUTPUT"] != "DROP" or _gm_reaches(s, "example.com") \
                        or _gm_reaches(s, "planted.example.net"):
                    problems.append(stage)
            net.build(sudo=False, who="root")
            if _gm_wrong_packets(net.read(), [])[1]:
                problems.append("root could not repair it")
            return (n, r.returncode, problems) if problems else None

    results = _gm_map(one, range(1, steps + 1))
    _gm_report("a failure at any step leaves it closed, unopenable and repairable", steps,
               [r for r in results if r])


def test_guard_model_start_command_needs_the_firewall() -> None:
    """The real postStartCommand, under stubs: a firewall that fails or is
    missing fails the start; avahi failing does not."""
    print("\n[guard-model: container start]")
    cmd = json.loads((REPO / "devcontainer/devcontainer.json").read_text())["postStartCommand"]
    for fw, avahi, want in ((0, 0, True), (0, 1, True), (1, 0, False), (127, 1, False)):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "sudo").write_text(
                f'#!/bin/sh\ncase "$1" in *init-firewall.sh) cat >/dev/null; exit {fw};; esac\nexit {avahi}\n')
            (d / "step").write_text(f'#!/bin/sh\necho x >> "{d}/ran"\n')
            for f in ("sudo", "step"):
                (d / f).chmod(0o755)
            run_cmd = re.sub(r"(?<!sudo )/usr/local/bin/[a-z-]+\.sh", str(d / "step"), cmd)
            r = subprocess.run(["sh", "-c", run_cmd], capture_output=True, text=True, stdin=subprocess.DEVNULL,
                               env={"PATH": f"{d}:/usr/bin:/bin", "HOME": td})
            check(f"[guard-model] firewall rc={fw}, avahi rc={avahi}: start {'succeeds' if want else 'fails'}",
                  (r.returncode == 0) == want and (d / "ran").exists() == want, r.stderr)


def test_guard_model_firewall_two_runs_at_once() -> None:
    print("\n[guard-model: firewall, two runs at once]")

    def race(_):
        with tempfile.TemporaryDirectory() as td:
            net = _GmNet(Path(td))
            with ThreadPoolExecutor(max_workers=2) as pool:
                rs = list(pool.map(lambda a: net.build(*a[0], who=a[1]),
                                   [(("extra.example.org",), "boot"), (("extra.example.org",), "session")]))
            s = net.read()
            builders = {c[-1] for c in s["changes"] if c[:2] == ["ipset", "add"]}
            return None if len(builders) <= 1 and s["policy"]["OUTPUT"] == "DROP" \
                and not _gm_reaches(s, "example.com") else (builders, [r.returncode for r in rs])

    _gm_report("only one of them builds, and the result is closed", 10,
               [r for r in _gm_map(race, range(10)) if r])
