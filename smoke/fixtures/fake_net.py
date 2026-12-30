#!/usr/bin/env python3
"""Fake iptables/ipset/curl/dig/ip/getent/aggregate for checks_66.

One JSON file ($FAKE_NET_STATE) stands in for a container's network namespace,
so the real init-firewall.sh can run start to finish with no root and no real
network. It is deliberately strict: a call it does not recognise exits 64, so a
new rule in the script fails the test instead of being quietly ignored.
$FAKE_NET_FAIL_AT=n makes the n-th state-changing call fail.
"""
import fcntl
import ipaddress
import json
import os
import sys
from pathlib import Path

HOST_IP = "172.17.0.1"
HOST_INTERNAL = "192.168.65.254"
DNS = {
    "registry.npmjs.org": "104.16.0.1", "api.anthropic.com": "160.79.104.10",
    "api.zotero.org": "3.3.3.3", "seed.radicle.garden": "5.5.5.5",
    "download.swift.org": "17.1.1.1", "sentry.io": "35.1.1.1",
    "statsig.com": "34.1.1.1", "marketplace.visualstudio.com": "13.1.1.1",
    "vscode.blob.core.windows.net": "20.1.1.1",
    "update.code.visualstudio.com": "13.2.2.2",
    "extra.example.org": "66.6.6.6", "planted.example.net": "77.7.7.7",
    "example.com": "93.184.216.34", "api.github.com": "4.5.6.7",
}
META = {"web": ["1.2.3.0/24"], "api": ["4.5.6.0/24"], "git": ["7.8.9.0/24"]}


def fresh():
    return {"policy": {"INPUT": "ACCEPT", "FORWARD": "ACCEPT", "OUTPUT": "ACCEPT"},
            "rules": {"INPUT": [], "FORWARD": [], "OUTPUT": []},
            "sets": {}, "changes": [], "calls": 0}


def parse_rule(args):
    rule, it = {}, iter(args)
    for a in it:
        if a in ("-p", "--dport", "--sport", "-s", "-d", "-i", "-o", "-j", "--state",
                 "--reject-with"):
            rule[a] = next(it)
        elif a == "-m":
            if next(it) not in ("state", "set"):
                raise ValueError(args)
        elif a == "--match-set":
            rule["set"] = next(it)
            if next(it) != "dst":
                raise ValueError(args)
        else:
            raise ValueError(args)
    return rule


def verdict(state, chain, *, ip, proto="tcp", dport=443, sport=40000, lo=False, conn="NEW"):
    """What the recorded rules do with one packet: the first match decides."""
    addr = ipaddress.ip_address(ip)

    def inside(net):
        return addr in ipaddress.ip_network(net, strict=False)

    for r in state["rules"][chain]:
        if "-p" in r and r["-p"] != proto:
            continue
        if "--dport" in r and int(r["--dport"]) != dport:
            continue
        if "--sport" in r and int(r["--sport"]) != sport:
            continue
        if ("-o" in r or "-i" in r) and not lo:
            continue
        if "-d" in r and not inside(r["-d"]):
            continue
        if "-s" in r and not inside(r["-s"]):
            continue
        if "--state" in r and conn not in r["--state"].split(","):
            continue
        if "set" in r and not any(inside(n) for n in state["sets"].get(r["set"], [])):
            continue
        return r["-j"]
    return state["policy"][chain]


def main():
    tool, args = Path(sys.argv[0]).name, sys.argv[1:]
    if tool == "iptables-save":
        return 0
    if tool == "aggregate":
        sys.stdout.write(sys.stdin.read())
        return 0
    if tool == "ip":
        print(f"default via {HOST_IP} dev eth0")
        return 0
    if tool == "getent":
        print(f"{HOST_INTERNAL} STREAM host.docker.internal")
        return 0
    if tool == "dig":
        if args[-1] in DNS:
            print(f"{args[-1]}. 60 IN A {DNS[args[-1]]}")
        return 0

    path = Path(os.environ["FAKE_NET_STATE"])
    with open(path, "r+") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        state = json.load(fh)

        def save():
            fh.seek(0)
            fh.truncate()
            json.dump(state, fh)

        if tool == "curl":
            host = next(a for a in args if a.startswith("https://")).split("/")[2]
            if verdict(state, "OUTPUT", ip=DNS[host]) != "ACCEPT":
                return 7
            if any(a.endswith("/meta") for a in args):
                print(json.dumps(META) + "\n200")
            return 0

        if tool == "ipset" and args[:2] == ["list", "-n"]:
            print("\n".join(state["sets"]))
            return 0

        if tool == "iptables" and args == ["-S", "OUTPUT"]:
            print(f"-P OUTPUT {state['policy']['OUTPUT']}")
            return 0

        # Everything below changes state.
        state["calls"] += 1
        if state["calls"] == int(os.environ.get("FAKE_NET_FAIL_AT", "0")):
            save()
            return 1
        if tool == "ipset":
            args = [a for a in args if a not in ("-exist", "--exist")]
            verb, name = args[0], args[1]
            if verb == "create":
                if name in state["sets"]:
                    return 1
                state["sets"][name] = []
            elif verb == "destroy":
                if name not in state["sets"]:
                    return 1
                del state["sets"][name]
            elif verb == "add":
                state["sets"][name].append(args[2])
            else:
                return 64
        elif tool == "iptables":
            if args[0] == "-t":
                pass  # nat/mangle: the script only clears and restores these
            elif args == ["-F"]:
                state["rules"] = {c: [] for c in state["rules"]}
            elif args == ["-X"]:
                pass
            elif args[0] == "-P":
                state["policy"][args[1]] = args[2]
            elif args[0] == "-A":
                state["rules"][args[1]].append(parse_rule(args[2:]))
            else:
                return 64
        else:
            return 64
        state["changes"].append([tool, *args, os.environ.get("FAKE_NET_WHO", "")])
        save()
    return 0


if __name__ == "__main__":
    sys.exit(main())
