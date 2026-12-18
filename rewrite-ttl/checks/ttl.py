"""Starts the built AdGuard Home on free local ports, sets it up through its own HTTP API,
adds a DNS rewrite, a $dnsrewrite rule and a blocking rule, and reads the TTL of real DNS answers.

  python3 ttl.py rewrite   rewrite_response_ttl gives rewritten answers their own TTL; blocked answers keep theirs
  python3 ttl.py stock     without the setting, rewritten answers keep the blocked-response TTL, as before

Runs offline: every name asked is answered by AdGuard Home itself.
"""
import http.cookiejar, json, os, random, shutil, socket, struct, subprocess, sys, tempfile, time, urllib.request

MODE = sys.argv[1] if len(sys.argv) > 1 else "rewrite"
BIN = os.path.join(os.environ.get("MODJOLT_BUILD", ".apex/build"), "AdGuardHome" + (".exe" if os.name == "nt" else ""))
work = tempfile.mkdtemp(prefix="agh-ttl-")
proc = None


def end(code, msg=None):
    if msg:
        print(("FAIL: " if code else "") + msg)
    if proc and proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(10)
        except subprocess.TimeoutExpired:
            proc.kill()
    if code:
        try:
            print("--- AdGuard Home log (last lines) ---\n" + "".join(open(os.path.join(work, "log.txt")).readlines()[-25:]))
        except OSError:
            pass
    shutil.rmtree(work, ignore_errors=True)
    sys.exit(code)


def free_port(kind):
    s = socket.socket(socket.AF_INET, kind)
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def until(what, secs, fn):
    t = time.time() + secs
    while time.time() < t:
        try:
            v = fn()
            if v:
                return v
        except Exception:
            pass
        time.sleep(0.3)
    end(1, what)


web = free_port(socket.SOCK_STREAM)
dns = free_port(socket.SOCK_DGRAM)
jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def api(path, body=None, method=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(f"http://127.0.0.1:{web}{path}", data=data, method=method or ("POST" if data is not None else "GET"))
    if data is not None:
        req.add_header("Content-Type", "application/json")
    with opener.open(req, timeout=10) as r:
        raw = r.read()
        return json.loads(raw) if raw.strip().startswith((b"{", b"[")) else raw


def start():
    global proc
    log = open(os.path.join(work, "log.txt"), "a")
    proc = subprocess.Popen([BIN, "-w", work, "--web-addr", f"127.0.0.1:{web}", "--no-check-update", "--no-permcheck"],
                            stdout=log, stderr=subprocess.STDOUT)


def ask(name, qtype=1):
    """Sends one DNS query over UDP and returns (rcode, [(type, ttl), ...]) of the answer section."""
    qid = random.randrange(65536)
    q = struct.pack(">HHHHHH", qid, 0x0100, 1, 0, 0, 0)
    q += b"".join(bytes([len(p)]) + p.encode() for p in name.strip(".").split(".")) + b"\0" + struct.pack(">HH", qtype, 1)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(3)
    try:
        s.sendto(q, ("127.0.0.1", dns))
        m, _ = s.recvfrom(4096)
    finally:
        s.close()
    rid, flags, qd, an = struct.unpack(">HHHH", m[:8])
    if rid != qid:
        raise RuntimeError("wrong id")

    def skip(i):
        while True:
            n = m[i]
            if n == 0:
                return i + 1
            if n & 0xC0 == 0xC0:
                return i + 2
            i += n + 1

    i = 12
    for _ in range(qd):
        i = skip(i) + 4
    out = []
    for _ in range(an):
        i = skip(i)
        t, _c, ttl, ln = struct.unpack(">HHIH", m[i:i + 10])
        out.append((t, ttl))
        i += 10 + ln
    return flags & 0xF, out


def ttls(name, qtype=1):
    rc, ans = until(f"no DNS answer for {name}", 20, lambda: ask(name, qtype))
    if rc != 0 or not ans:
        end(1, f"{name}: rcode {rc}, {len(ans)} answers")
    return sorted({t for _, t in ans})


if not os.path.exists(BIN):
    end(1, f"{BIN} was not built")

# An existing installation: a small configuration file with local ports and no users. (The very first
# launch, with no file, insists on administrator rights before its setup page; the setup is not what we test.)
open(os.path.join(work, "AdGuardHome.yaml"), "w").write(
    f"http:\n  address: 127.0.0.1:{web}\ndns:\n  bind_hosts:\n    - 127.0.0.1\n  port: {dns}\n"
    "  upstream_dns:\n    - 127.0.0.1:9\nschema_version: 35\n")
start()
until("AdGuard Home did not start", 60, lambda: api("/control/status").get("running"))
api("/control/filtering/set_rules", {"rules": ["||blocked.test^", "||rule.test^$dnsrewrite=NOERROR;A;10.0.0.2"]})
api("/control/rewrite/add", {"domain": "nas.home.test", "answer": "192.168.1.20", "enabled": True})
api("/control/rewrite/add", {"domain": "alias.home.test", "answer": "nas.home.test", "enabled": True})
api("/control/dns_config", {"blocked_response_ttl": 10})

before = {n: ttls(n) for n in ("nas.home.test", "alias.home.test", "rule.test", "blocked.test")}
print("ok: before, TTLs are " + ", ".join(f"{n} {t}" for n, t in before.items()))
for n, t in before.items():
    if t != [10]:
        end(1, f"{n} should answer with the blocked-response TTL 10 before any change, got {t}")

if MODE == "stock":
    api("/control/dns_config", {"blocked_response_ttl": 20})
    after = {n: ttls(n) for n in ("nas.home.test", "rule.test", "blocked.test")}
    if any(t != [20] for t in after.values()):
        end(1, f"rewrites and blocks should still follow blocked_response_ttl, got {after}")
    print("ok: without rewrite_response_ttl, rewrites keep following blocked_response_ttl (20)")
    end(0, "OK: nothing changes without the setting")

api("/control/dns_config", {"rewrite_response_ttl": 300})
info = api("/control/dns_info")
if info.get("rewrite_response_ttl") != 300 or info.get("blocked_response_ttl") != 10:
    end(1, f"/control/dns_info should report rewrite_response_ttl 300 and blocked_response_ttl 10, got "
           f"{info.get('rewrite_response_ttl')} and {info.get('blocked_response_ttl')}")
print("ok: /control/dns_info reports rewrite_response_ttl 300, blocked_response_ttl 10")


def expect(stage):
    for n in ("nas.home.test", "alias.home.test", "rule.test"):
        t = ttls(n)
        if t != [300]:
            end(1, f"{stage}: {n} should answer with TTL 300, got {t}")
        print(f"ok: {stage}: {n} answers with TTL 300")
    t = ttls("blocked.test")
    if t != [10]:
        end(1, f"{stage}: blocked.test should keep TTL 10, got {t}")
    print(f"ok: {stage}: blocked.test keeps TTL 10")


expect("at once")

# The setting is written to AdGuardHome.yaml and read back after a restart.
proc.terminate()
proc.wait(15)
conf = open(os.path.join(work, "AdGuardHome.yaml")).read()
if "rewrite_response_ttl: 300" not in conf:
    end(1, "AdGuardHome.yaml does not hold rewrite_response_ttl: 300")
start()
until("AdGuard Home did not restart", 60, lambda: api("/control/status").get("running"))
expect("after a restart")
end(0, "OK: rewritten answers have their own TTL; blocked answers keep theirs")
