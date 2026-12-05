#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NullX v5 — Recon & Vulnerability Detection Framework
Detection-only | scope-enforced | rate-limited | stdlib only
Use ONLY on assets you own or are explicitly authorized to test.
"""
import sys, os, re, ssl, json, time, html, csv, socket, random, string, argparse, threading
import importlib.util, ipaddress, shlex, hashlib, base64, hmac, struct, gzip, zlib
import urllib.request, urllib.error, urllib.parse
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict, OrderedDict

try:
    import yaml
except Exception:
    yaml = None

VERSION = "5.0"
UA = "Mozilla/5.0 (X11; Linux x86_64) NullX/5.0"
SEVS = ["critical", "high", "medium", "low", "info"]
RANK = {s: i for i, s in enumerate(SEVS)}
USE_COLOR = True
SILENT = False
PLOCK = threading.Lock()
_COL = {"critical": "\033[91m\033[1m", "high": "\033[91m", "medium": "\033[93m", "low": "\033[96m", "info": "\033[90m"}

def col(sev, t): return f"{_COL[sev]}{t}\033[0m" if USE_COLOR else t
def dim(t): return f"\033[90m{t}\033[0m" if USE_COLOR else t

def out(s="", force=False):
    if SILENT and not force: return
    with PLOCK: print(s, flush=True)

# ═══════════════════════ Scope Guard ═══════════════════════
class Scope:
    def __init__(self, inc=(), exc=()):
        self.inc = [self._p(x) for x in inc]
        self.exc = [self._p(x) for x in exc]
    @staticmethod
    def _p(x):
        x = x.strip().lower()
        if re.match(r"^[\d.]+/\d+$", x): return ("net", ipaddress.ip_network(x, strict=False))
        x = re.sub(r"^https?://", "", x).split("/")[0].split(":")[0]
        return ("wild", x[2:]) if x.startswith("*.") else ("exact", x)
    @staticmethod
    def _m(p, host):
        k, v = p
        if k == "net":
            try: return ipaddress.ip_address(host) in v
            except ValueError: return False
        return host.endswith("." + v) if k == "wild" else host == v
    def allows(self, host):
        h = (host or "").lower().rstrip(".")
        if any(self._m(p, h) for p in self.exc): return False
        return any(self._m(p, h) for p in self.inc)
    @classmethod
    def from_file(cls, path):
        inc, exc = [], []
        for line in open(path, encoding="utf-8"):
            line = line.split("#")[0].strip()
            if line: (exc if line.startswith("-") else inc).append(line.lstrip("-").strip())
        return cls(inc, exc)

# ═══════════════════════ Rate Limiter ═══════════════════════
class Limiter:
    def __init__(self, rps):
        self.base = 1.0 / rps if rps and rps > 0 else 0
        self.mult, self.nxt, self.lock = {}, {}, threading.Lock()
    def wait(self, host):
        if not self.base: return
        with self.lock:
            now = time.monotonic()
            t = max(now, self.nxt.get(host, 0))
            self.nxt[host] = t + self.base * self.mult.get(host, 1) * random.uniform(0.9, 1.2)
        if t > now: time.sleep(t - now)
    def penalize(self, host):
        with self.lock: self.mult[host] = min(8, self.mult.get(host, 1) * 2)

# ═══════════════════════ HTTP Client ═══════════════════════
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None

class Resp:
    def __init__(self, status, headers, cookies, body, raw_len, url, method, rh, rb, elapsed, raw=b""):
        self.status, self.headers, self.cookies, self.body = status, headers, cookies, body
        self.len, self.url, self.method, self.rh, self.rb, self.elapsed = raw_len, url, method, rh, rb, elapsed
        self.raw = raw
    @property
    def hdr_text(self): return "\n".join(f"{k}: {v}" for k, v in self.headers.items())
    def curl(self):
        c = "curl -sk -i" + ("" if self.method == "GET" else f" -X {self.method}")
        for k, v in self.rh.items():
            if k.lower() not in ("user-agent", "accept-encoding", "connection", "accept"):
                c += " -H " + shlex.quote(f"{k}: {v}")
        if self.rb: c += " -d " + shlex.quote(self.rb if isinstance(self.rb, str) else self.rb.decode("utf-8", "ignore"))
        return c + " " + shlex.quote(self.url)

class Client:
    def __init__(self, scope, limiter, headers=None, proxy=None, timeout=10, ua=UA):
        ctx = ssl.create_default_context()
        ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
        try: ctx.set_ciphers("DEFAULT:@SECLEVEL=1")
        except Exception: pass
        hs = [urllib.request.HTTPSHandler(context=ctx), NoRedirect(),
              urllib.request.ProxyHandler({"http": proxy, "https": proxy} if proxy else {})]
        self.opener = urllib.request.build_opener(*hs)
        self.scope, self.limiter, self.timeout, self.ua = scope, limiter, timeout, ua
        self.headers = headers or {}
        self.stats = {"requests": 0, "blocked": 0, "errors": 0}
        self.lock = threading.Lock()
        self.cookies = {}  # jar-like
    def request(self, method, url, headers=None, body=None, follow=False, ext=False, maxread=400000, timeout=None):
        h = {"User-Agent": self.ua, "Accept": "*/*", "Accept-Encoding": "identity", "Connection": "close"}
        if self.cookies:
            h["Cookie"] = "; ".join(f"{k}={v}" for k, v in self.cookies.items())
        h.update(self.headers); h.update(headers or {})
        data = body.encode() if isinstance(body, str) else body
        for _ in range(6):
            host = urllib.parse.urlparse(url).hostname or ""
            if not ext and not self.scope.allows(host):
                with self.lock: self.stats["blocked"] += 1
                return None
            self.limiter.wait(host)
            t0 = time.time()
            try:
                r = self.opener.open(urllib.request.Request(url, data=data, headers=h, method=method),
                                     timeout=timeout or self.timeout)
            except urllib.error.HTTPError as e:
                r = e
            except Exception:
                with self.lock: self.stats["errors"] += 1
                return None
            try: raw = r.read(maxread)
            except Exception: raw = b""
            status = getattr(r, "status", None) or r.code
            hd = {k.lower(): v for k, v in r.headers.items()}
            ck = r.headers.get_all("Set-Cookie") or []
            for c in ck:
                parts = c.split(";")[0].split("=", 1)
                if len(parts) == 2: self.cookies[parts[0].strip()] = parts[1].strip()
            with self.lock: self.stats["requests"] += 1
            if status in (429, 503): self.limiter.penalize(host)
            if follow and status in (301, 302, 303, 307, 308) and hd.get("location"):
                url = urllib.parse.urljoin(url, hd["location"]); method, data = "GET", None
                continue
            try: body_str = raw.decode("utf-8", "ignore")
            except Exception: body_str = raw.decode("latin-1", "ignore")
            return Resp(status, hd, ck, body_str, len(raw), url, method, h, body, time.time() - t0, raw)
        return None

# ═══════════════════════ Findings Store ═══════════════════════
_RED = re.compile(r"(?i)((?:pass(?:word|wd)?|secret|token|key|auth|credential)[\w\-]*[\"']?\s*[=:]\s*[\"']?)([^\s\"',;]{3,})")
def redact(t, off=False):
    return t if off else _RED.sub(lambda m: m.group(1) + "[REDACTED]", t)

class Store:
    def __init__(self, outdir, minsev="info"):
        os.makedirs(outdir, exist_ok=True)
        self.items, self.keys, self.lock = [], set(), threading.Lock()
        self.min = RANK[minsev]
        self.jl = open(os.path.join(outdir, "findings.jsonl"), "a", encoding="utf-8")
    def add(self, **f):
        if RANK[f["severity"]] > self.min: return
        key = (f.get("host"), f["id"], f.get("url"))
        with self.lock:
            if key in self.keys: return
            self.keys.add(key)
            f["time"] = datetime.now().isoformat(timespec="seconds")
            self.items.append(f)
            self.jl.write(json.dumps(f, ensure_ascii=False) + "\n"); self.jl.flush()
        ex = (" " + dim(str(f["extracted"][:3]))) if f.get("extracted") else ""
        out(f"[{col(f['severity'], f['severity'])}] [{f['id']}] {f['url']}{ex}", force=True)

# ═══════════════════════ Template Engine ═══════════════════════
def render(s, base):
    if not isinstance(s, str): return s
    p = urllib.parse.urlparse(base)
    return (s.replace("{{BaseURL}}", base.rstrip("/")).replace("{{RootURL}}", base.rstrip("/"))
             .replace("{{Hostname}}", p.netloc).replace("{{Host}}", p.hostname or ""))

def _part(m, r):
    p = m.get("part", "body")
    return r.body if p == "body" else r.hdr_text if p == "header" else r.hdr_text + "\n" + r.body

def run_matcher(m, r):
    t, ok = m["type"], False
    if t == "status": ok = r.status in m["status"]
    elif t == "size": ok = m.get("min", 0) <= r.len <= m.get("max", 10 ** 9)
    elif t in ("word", "regex"):
        txt, items = _part(m, r), m.get("words" if t == "word" else "regex", [])
        if t == "word" and m.get("case-insensitive"): txt, items = txt.lower(), [w.lower() for w in items]
        f = (lambda x: x in txt) if t == "word" else (lambda x: re.search(x, txt) is not None)
        ok = all(map(f, items)) if m.get("condition", "or") == "and" else any(map(f, items))
    elif t == "dsl":
        try:
            expr = m["dsl"][0]
            ctx_vars = {"status_code": r.status, "body": r.body, "content_length": r.len,
                        "all_headers": r.hdr_text, "duration": r.elapsed}
            if "contains" in expr and "body" in expr:
                mm = re.search(r'contains\(body,\s*["\']([^"\']+)["\']\)', expr)
                if mm: ok = mm.group(1) in r.body
            elif "contains" in expr and "all_headers" in expr:
                mm = re.search(r'contains\(all_headers,\s*["\']([^"\']+)["\']\)', expr)
                if mm: ok = mm.group(1) in r.hdr_text
        except Exception: ok = False
    return (not ok) if m.get("negative") else ok

def match_all(rq, r):
    ms = rq.get("matchers", [])
    if not ms: return False
    res = [run_matcher(m, r) for m in ms]
    return all(res) if rq.get("matchers-condition", "and") == "and" else any(res)

def extract(rq, r):
    vals = []
    for e in rq.get("extractors", []):
        txt = _part(e, r)
        for pat in e.get("regex", []):
            for m in re.finditer(pat, txt): vals.append(m.group(e.get("group", 0)))
    return list(dict.fromkeys(vals))[:20]

def evidence(rq, r):
    for m in rq.get("matchers", []):
        if m.get("negative"): continue
        txt = _part(m, r)
        if m["type"] == "regex":
            for pat in m["regex"]:
                x = re.search(pat, txt)
                if x: return txt[max(0, x.start() - 40):x.end() + 160]
        if m["type"] == "word":
            for w in m["words"]:
                i = txt.find(w) if not m.get("case-insensitive") else txt.lower().find(w.lower())
                if i >= 0: return txt[max(0, i - 40):i + len(w) + 160]
    return r.body[:200]

def is_soft(r, soft):
    return soft and r.status == 200 and abs(len(r.body) - soft[0]) <= 40 and r.body[:200] == soft[1][:200]

def run_template(ctx, t, base, soft):
    info = t["info"]
    for rq in t["requests"]:
        meth = rq.get("method", "GET")
        for p in rq["path"]:
            url = render(p, base)
            hd = {k: render(v, base) for k, v in (rq.get("headers") or {}).items()}
            r = ctx.cl.request(meth, url, headers=hd, body=render(rq.get("body"), base), follow=rq.get("redirects", False))
            if r is None or (meth == "GET" and is_soft(r, soft)): continue
            if match_all(rq, r):
                ctx.store.add(id=t["id"], name=info["name"], severity=info["severity"],
                              confidence=info.get("confidence", "confirmed"),
                              host=urllib.parse.urlparse(url).hostname, url=url,
                              description=info.get("description", ""), remediation=info.get("remediation", ""),
                              evidence=redact(evidence(rq, r), ctx.args.no_redact)[:500],
                              curl=r.curl(), tags=info.get("tags", []), extracted=extract(rq, r),
                              reference=info.get("reference", []))
                if rq.get("stop-at-first-match", True): break

# ═══════════════════════ Template Helper ═══════════════════════
def T(id, name, sev, paths, regex=(), words=(), status=(200,), tags="exposure", fix="", nohtml=True,
      method="GET", body=None, headers=None, part="body", cond="or", conf="confirmed", desc="", dsl=()):
    ms = [{"type": "status", "status": list(status)}]
    if regex: ms.append({"type": "regex", "part": part, "regex": list(regex), "condition": cond})
    if words: ms.append({"type": "word", "part": part, "words": list(words), "condition": cond})
    if dsl: ms.append({"type": "dsl", "dsl": list(dsl)})
    if nohtml: ms.append({"type": "regex", "part": "body", "regex": [r"(?is)^\s*(<!doctype html|<html)"], "negative": True})
    return {"id": id, "info": {"name": name, "severity": sev, "tags": tags.split(","), "description": desc or name,
                               "remediation": fix, "confidence": conf},
            "requests": [{"method": method, "path": ["{{BaseURL}}" + p for p in paths],
                          "headers": headers or {}, "body": body, "matchers": ms, "stop-at-first-match": True}]}

ROTATE = "Remove the file from the web root and rotate every secret it contains."
RESTRICT = "Restrict access (IP allowlist / authentication) or remove it from production."
JSONH = {"Content-Type": "application/json"}

# ═══════════════════════ Built-in Templates ═══════════════════════
BUILTIN = [
    T("env-file", "Exposed .env file", "critical", ["/.env", "/.env.local", "/.env.production", "/.env.backup", "/app/.env", "/config/.env", "/api/.env", "/.env.bak", "/.env.old", "/.env.save"],
      regex=[r"(?mi)^(DB_|APP_|SECRET|API|KEY|PASS|AWS|MAIL|REDIS|DATABASE|JWT|TOKEN)[A-Z0-9_]*\s*=\s*\S"], fix=ROTATE),
    T("git-config", "Exposed .git repository", "high", ["/.git/config"], words=["[core]"], fix="Block /.git in the web server and rotate any leaked secrets.", tags="exposure,git"),
    T("git-head", "Exposed .git/HEAD", "high", ["/.git/HEAD"], regex=[r"^ref: refs/heads/"], fix="Block /.git in the web server.", tags="exposure,git"),
    T("git-index", "Exposed .git/index", "high", ["/.git/index"], regex=[r"DIRC"], fix="Block /.git.", tags="exposure,git"),
    T("svn-entries", "Exposed .svn metadata", "medium", ["/.svn/entries"], regex=[r"(?m)^dir$"], fix="Block .svn."),
    T("hg-hgrc", "Exposed Mercurial metadata", "medium", ["/.hg/hgrc"], words=["[paths]"], fix="Block .hg."),
    T("ds-store", "Exposed .DS_Store", "low", ["/.DS_Store"], words=["Bud1"], fix="Delete .DS_Store files from deployments."),
    T("sql-dump", "Exposed SQL dump", "critical", ["/backup.sql", "/db.sql", "/dump.sql", "/database.sql", "/data.sql", "/mysql.sql", "/site.sql", "/wp.sql", "/dump.sql.gz", "/backup.sql.gz", "/db.sql.gz"],
      regex=[r"(?i)(CREATE TABLE|INSERT INTO|DROP TABLE IF EXISTS)"], fix=ROTATE),
    T("archive-backup", "Exposed backup archive", "high", ["/backup.zip", "/www.zip", "/site.zip", "/public_html.zip", "/backup.tar.gz", "/backup.tar", "/web.zip", "/html.zip", "/backup.rar", "/backup.7z", "/site.tar.gz"],
      regex=[r"^(PK\x03\x04|\x1f|\x37\x7a\xbc\xaf)"], fix=ROTATE),
    T("wp-config-backup", "Exposed wp-config backup", "critical", ["/wp-config.php.bak", "/wp-config.php~", "/wp-config.php.save", "/wp-config.old", "/wp-config.txt", "/wp-config.php.orig", "/wp-config.bak", "/wp-config.php.swp", "/.wp-config.php.swp"],
      regex=[r"DB_PASSWORD"], fix=ROTATE, tags="exposure,wordpress"),
    T("config-backup", "Exposed configuration backup", "high", ["/config.php.bak", "/config.inc.php.bak", "/configuration.php.bak", "/settings.py.bak", "/config.old", "/config.inc.bak", "/settings.bak"],
      regex=[r"(?i)(password|passwd|secret|db_pass)\s*[=:]"], fix=ROTATE),
    T("phpinfo", "phpinfo() exposed", "high", ["/phpinfo.php", "/info.php", "/php_info.php", "/test.php", "/i.php"], words=["PHP Version", "phpinfo()"], nohtml=False, fix="Delete phpinfo files.", tags="exposure,php"),
    T("aws-credentials", "Exposed AWS credentials", "critical", ["/.aws/credentials", "/.aws/config"], regex=[r"aws_access_key_id"], fix=ROTATE),
    T("npmrc", "Exposed .npmrc token", "critical", ["/.npmrc"], regex=[r"_authToken"], fix=ROTATE),
    T("git-credentials", "Exposed .git-credentials", "critical", ["/.git-credentials"], regex=[r"https?://[^:\s]+:[^@\s]+@"], fix=ROTATE),
    T("netrc", "Exposed .netrc", "critical", ["/.netrc"], regex=[r"machine \S+ login"], fix=ROTATE),
    T("ssh-private-key", "Exposed SSH private key", "critical", ["/.ssh/id_rsa", "/id_rsa", "/.ssh/id_ed25519", "/id_dsa", "/id_ecdsa"],
      regex=[r"BEGIN (OPENSSH|RSA|EC|DSA)? ?PRIVATE KEY"], fix=ROTATE),
    T("ssh-known-hosts", "Exposed .ssh/known_hosts", "low", ["/.ssh/known_hosts"], regex=[r"^[\w.\-]+(,\S+)? \S{20,}"], fix=ROTATE),
    T("htpasswd", "Exposed .htpasswd", "high", ["/.htpasswd"], regex=[r"(?m)^[\w.-]+:(\$apr1\$|\$2y\$|\{SHA\}|[./A-Za-z0-9]{13})"], fix=ROTATE),
    T("terraform-state", "Exposed Terraform state", "critical", ["/terraform.tfstate", "/.terraform/terraform.tfstate", "/terraform.tfstate.backup"], regex=[r"terraform_version"], fix=ROTATE),
    T("sftp-config", "Exposed SFTP config", "high", ["/sftp-config.json", "/.vscode/sftp.json"], regex=[r'"(password|privateKey|passphrase)"'], fix=ROTATE),
    T("gcp-service-account", "Exposed GCP service account key", "critical", ["/serviceAccountKey.json", "/service-account.json", "/credentials.json", "/gcp-credentials.json", "/serviceAccount.json"], regex=[r"private_key_id"], fix=ROTATE),
    T("docker-compose", "Exposed docker-compose file", "high", ["/docker-compose.yml", "/docker-compose.yaml", "/compose.yml"], words=["services:"], fix=ROTATE),
    T("dockerfile", "Exposed Dockerfile", "low", ["/Dockerfile"], regex=[r"(?m)^FROM \S+"], fix="Do not publish build files."),
    T("ci-config", "Exposed CI configuration", "medium", ["/.gitlab-ci.yml", "/.travis.yml", "/.circleci/config.yml", "/Jenkinsfile", "/.drone.yml", "/azure-pipelines.yml", "/bitbucket-pipelines.yml", "/.github/workflows/main.yml"],
      regex=[r"(?m)^(stages:|script:|pipeline|language:|version: ?2|jobs:|on:)"], fix="Do not publish CI files."),
    T("db-config", "Exposed database config", "high", ["/config/database.yml", "/application.properties", "/appsettings.json", "/web.config", "/application.yml", "/application-prod.yml", "/application-prod.properties", "/config.json", "/config.yaml", "/config.yml"],
      regex=[r"(?mi)^\s*(password|username|DB_PASSWORD|db_password):", r"(?m)^(spring\.datasource|jdbc)", r"ConnectionStrings|\"Password\"", r"<connectionStrings"], fix=ROTATE),
    T("web-inf", "Exposed WEB-INF/web.xml", "high", ["/WEB-INF/web.xml"], regex=[r"<web-app"], fix="Block WEB-INF at the proxy.", tags="exposure,java"),
    T("shell-history", "Exposed shell history", "high", ["/.bash_history", "/.mysql_history", "/.zsh_history", "/.python_history", "/.psql_history"], regex=[r"(?m)^(ls|cd|sudo|ssh|mysql|cat|git|curl|wget|python) "], fix=ROTATE),
    T("idea-workspace", "Exposed IDE metadata", "low", ["/.idea/workspace.xml", "/.idea/modules.xml"], regex=[r"<project version"], fix="Remove IDE folders from deployments."),
    T("vscode-settings", "Exposed VSCode settings", "low", ["/.vscode/settings.json", "/.vscode/launch.json"], regex=[r"\"(python|go|java|node)\."], fix="Remove .vscode from deployments."),
    T("laravel-log", "Exposed Laravel log", "high", ["/storage/logs/laravel.log", "/storage/logs/laravel-2024-01-01.log"], regex=[r"\[\d{4}-\d{2}-\d{2}[ T][\d:]+\] \w+\.(ERROR|INFO|DEBUG)"], fix="Serve only /public.", tags="exposure,laravel"),
    T("laravel-ignition", "Laravel Ignition exposed (debug mode)", "high", ["/_ignition/health-check", "/_ignition/execute-solution"], regex=[r"can_execute_commands"], fix="Set APP_DEBUG=false and upgrade Ignition.", tags="misconfig,laravel"),
    T("symfony-profiler", "Symfony profiler exposed", "high", ["/_profiler/", "/app_dev.php/_profiler/", "/_profiler/latest"], words=["Symfony Profiler"], nohtml=False, fix="Disable dev front controller in production.", tags="misconfig,symfony"),
    T("symfony-env", "Symfony .env exposed via profiler", "critical", ["/_profiler/phpinfo", "/app_dev.php/_profiler/phpinfo"], words=["PHP Version"], nohtml=False, fix="Disable profiler in prod.", tags="exposure,symfony"),
    T("spring-actuator-env", "Spring Boot actuator /env exposed", "critical", ["/actuator/env", "/env", "/actuator/configprops", "/actuator/heapdump"],
      regex=[r'"(activeProfiles|propertySources)"', r"Heap dump"], fix="Restrict actuator endpoints.", tags="misconfig,spring"),
    T("spring-actuator", "Spring Boot actuator exposed", "medium", ["/actuator", "/actuator/", "/actuator/mappings", "/actuator/beans", "/actuator/info", "/actuator/health"], regex=[r'"_links"', r'"contexts"', r'"status":"UP"'], fix="Restrict actuator endpoints.", tags="misconfig,spring"),
    T("jolokia", "Jolokia JMX endpoint exposed", "high", ["/jolokia/list", "/actuator/jolokia/list"], words=['"value"', '"status":200'], cond="and", fix=RESTRICT, tags="misconfig,java"),
    T("prometheus-metrics", "Prometheus metrics exposed", "medium", ["/metrics"], regex=[r"(?m)^# (HELP|TYPE) "], fix=RESTRICT, tags="misconfig"),
    T("prometheus-config", "Prometheus API exposed", "high", ["/api/v1/status/config", "/api/v1/targets", "/api/v1/label/__name__/values"], regex=[r"global:", r'"status":"success"'], fix=RESTRICT, tags="misconfig"),
    T("apache-status", "Apache server-status exposed", "medium", ["/server-status", "/server-info", "/server-status?auto"], words=["Apache Server Status", "Apache Server Information"], nohtml=False, fix="Restrict to localhost.", tags="misconfig,apache"),
    T("nginx-status", "nginx stub_status exposed", "low", ["/nginx_status", "/stub_status", "/status"], regex=[r"Active connections: \d+"], fix="Restrict to localhost.", tags="misconfig,nginx"),
    T("go-pprof", "Go pprof exposed", "high", ["/debug/pprof/", "/debug/pprof/cmdline", "/debug/pprof/heap"], words=["Types of profiles available", "profile?debug"], nohtml=False, fix=RESTRICT, tags="misconfig,go"),
    T("go-expvar", "Go expvar exposed", "high", ["/debug/vars"], regex=[r'"cmdline"\s*:'], fix=RESTRICT, tags="misconfig,go"),
    T("werkzeug-console", "Werkzeug debug console exposed", "high", ["/console"], regex=[r"(?i)(werkzeug|interactive console)"], nohtml=False, fix="Disable Flask debug mode.", tags="misconfig,flask"),
    T("django-debug", "Django DEBUG=True", "medium", ["/nx-404-check-9f3"], status=(404,), words=["DEBUG = True"], nohtml=False, fix="Set DEBUG=False.", tags="misconfig,django"),
    T("jenkins-script", "Jenkins Script Console reachable", "critical", ["/script", "/jenkins/script"], words=["Jenkins", "Script Console"], cond="and", nohtml=False, fix="Require authentication.", tags="misconfig,jenkins"),
    T("jenkins-api", "Jenkins API readable anonymously", "medium", ["/api/json?tree=jobs%5Bname%5D", "/jenkins/api/json?tree=jobs%5Bname%5D"], regex=[r'"jobs"\s*:'], fix="Disable anonymous read.", tags="misconfig,jenkins"),
    T("elasticsearch-open", "Elasticsearch accessible without auth", "critical", ["/_cat/indices?v", "/_cluster/health", "/_nodes"], words=["health status index", "cluster_name", "node.role"], fix="Enable security / bind to localhost.", tags="misconfig,elasticsearch"),
    T("kibana-open", "Kibana status exposed", "medium", ["/api/status", "/app/kibana"], words=['"build_hash"', '"number"', '"version"'], fix=RESTRICT, tags="misconfig,kibana"),
    T("docker-api", "Docker Remote API exposed", "critical", ["/version", "/v1.24/version", "/containers/json", "/v1.24/containers/json"], regex=[r'"ApiVersion"', r'"Image"'], fix="Never expose the Docker socket/API.", tags="misconfig,docker"),
    T("docker-registry", "Docker registry catalog exposed", "high", ["/v2/_catalog"], regex=[r'"repositories"'], fix="Require registry auth.", tags="misconfig,docker"),
    T("etcd-exposed", "etcd exposed", "high", ["/version", "/v2/keys/"], regex=[r'"etcdserver"', r'"node"'], fix=RESTRICT, tags="misconfig"),
    T("consul-exposed", "Consul API exposed", "high", ["/v1/agent/self", "/v1/catalog/services"], regex=[r'"Config"', r'"Service"\s*:'], fix="Enable ACLs.", tags="misconfig,consul"),
    T("k8s-api-open", "Kubernetes API accessible anonymously", "critical", ["/api/v1/namespaces", "/api/v1/pods", "/api"], regex=[r'"kind"\s*:\s*"(NamespaceList|PodList|APIVersions)"'], fix="Disable anonymous auth.", tags="misconfig,k8s"),
    T("k8s-version", "Kubernetes version disclosed", "low", ["/version"], regex=[r"gitVersion"], fix="Restrict API server access.", tags="misconfig,k8s"),
    T("kube-config", "Exposed kubeconfig", "critical", ["/.kube/config", "/kubeconfig", "/config.yaml"], regex=[r"(?s)clusters:.*server:"], fix=ROTATE),
    T("solr-admin", "Solr admin exposed", "high", ["/solr/admin/info/system?wt=json"], regex=[r'"solr_home"|"lucene"'], fix=RESTRICT, tags="misconfig,solr"),
    T("couchdb-open", "CouchDB accessible without auth", "high", ["/_all_dbs", "/_utils/"], regex=[r'^\["[^"]*"', r"CouchDB"], fix="Require admin auth.", tags="misconfig,couchdb"),
    T("traefik-dashboard", "Traefik dashboard exposed", "high", ["/api/rawdata", "/dashboard/"], regex=[r'"routers"', r"Traefik"], fix=RESTRICT, tags="misconfig,traefik"),
    T("rabbitmq-mgmt", "RabbitMQ management exposed", "high", ["/api/overview"], regex=[r'"rabbitmq_version"'], fix=RESTRICT, tags="misconfig,rabbitmq"),
    T("portainer", "Portainer exposed", "high", ["/api/system/status"], regex=[r'"Portainer"'], fix=RESTRICT, tags="misconfig,docker"),
    T("grafana", "Grafana accessible", "info", ["/api/health", "/login"], regex=[r'"database":"ok"', r"Grafana"], nohtml=False, fix="", tags="panel,grafana"),
    T("phpmyadmin", "phpMyAdmin exposed", "medium", ["/phpmyadmin/", "/pma/", "/phpMyAdmin/", "/phpmyadmin/index.php"], words=["phpMyAdmin"], nohtml=False, fix=RESTRICT, tags="panel,php"),
    T("adminer", "Adminer exposed", "medium", ["/adminer.php", "/adminer/", "/adminer/index.php"], words=["Adminer"], nohtml=False, fix=RESTRICT, tags="panel,php"),
    T("tomcat-manager", "Tomcat Manager reachable", "medium", ["/manager/html", "/host-manager/html"], status=(401, 200), words=["Tomcat Manager", "Tomcat Web Application Manager", "Tomcat Virtual Host Manager"], part="all", nohtml=False, fix=RESTRICT, tags="panel,tomcat"),
    T("wp-user-enum", "WordPress user enumeration via REST", "medium", ["/wp-json/wp/v2/users"], regex=[r'"slug"\s*:'], fix="Restrict the users REST route.", tags="wordpress"),
    T("wp-debug-log", "WordPress debug.log exposed", "high", ["/wp-content/debug.log"], regex=[r"(PHP (Warning|Notice|Fatal error)|WordPress database error)"], fix="Disable WP_DEBUG_LOG or move the file.", tags="exposure,wordpress"),
    T("wp-xmlrpc", "WordPress xmlrpc.php enabled", "low", ["/xmlrpc.php"], status=(200, 405), words=["XML-RPC server accepts POST requests only"], nohtml=False, fix="Disable XML-RPC if unused.", tags="wordpress"),
    T("drupal-changelog", "Drupal version disclosed", "low", ["/CHANGELOG.txt"], regex=[r"Drupal \d+\.\d+"], fix="Remove CHANGELOG.txt.", tags="drupal"),
    T("joomla-version", "Joomla version disclosed", "low", ["/administrator/manifests/files/joomla.xml"], regex=[r"<version>[\d.]+</version>"], fix="Restrict /administrator.", tags="joomla"),
    T("dir-listing", "Directory listing enabled", "medium", ["/uploads/", "/images/", "/img/", "/files/", "/backup/", "/backups/", "/logs/", "/tmp/", "/temp/", "/old/", "/dump/", "/data/", "/private/", "/admin/", "/api/"],
      regex=[r"(?i)<title>Index of /|Directory listing for /"], nohtml=False, fix="Disable autoindex / Options -Indexes.", tags="misconfig"),
    T("swagger-exposed", "API documentation exposed", "low", ["/swagger-ui.html", "/swagger-ui/", "/swagger/index.html", "/api-docs", "/v2/api-docs", "/v3/api-docs", "/swagger.json", "/openapi.json", "/api/swagger.json", "/docs", "/redoc"],
      regex=[r'(?i)swagger-ui|"swagger"\s*:|"openapi"\s*:|redoc'], nohtml=False, fix="Restrict docs in production.", tags="api"),
    T("graphql-endpoint", "GraphQL endpoint found", "info", ["/graphql", "/api/graphql", "/v1/graphql", "/query"], regex=[r'"__typename"'], method="POST", body='{"query":"{__typename}"}', headers=JSONH, tags="api,graphql"),
    T("graphql-introspection", "GraphQL introspection enabled", "medium", ["/graphql", "/api/graphql", "/v1/graphql"], regex=[r'"queryType"'], method="POST", body='{"query":"{__schema{queryType{name}}}"}', headers=JSONH, fix="Disable introspection in production.", tags="api,graphql"),
    T("crossdomain-wildcard", "Permissive crossdomain.xml", "medium", ["/crossdomain.xml"], regex=[r'allow-access-from domain="\*"'], fix="Restrict allowed domains.", nohtml=False),
    T("clientaccesspolicy", "Permissive clientaccesspolicy.xml", "medium", ["/clientaccesspolicy.xml"], regex=[r'<domain uri="\*"'], fix="Restrict domains.", nohtml=False),
    T("security-txt", "security.txt present", "info", ["/.well-known/security.txt", "/security.txt"], words=["Contact:"], nohtml=False, tags="recon"),
    T("sitemap", "sitemap.xml present", "info", ["/sitemap.xml", "/sitemap_index.xml"], words=["<urlset", "<sitemapindex"], nohtml=False, tags="recon"),
    T("robots-txt", "robots.txt present", "info", ["/robots.txt"], words=["User-agent:"], nohtml=False, tags="recon"),
    T("humans-txt", "humans.txt present", "info", ["/humans.txt"], words=["/* TEAM */"], nohtml=False, tags="recon"),
]

# robots-interesting
BUILTIN.append({"id": "robots-interesting", "info": {"name": "robots.txt reveals interesting paths", "severity": "info",
    "tags": ["recon"], "description": "robots.txt lists sensitive-looking paths", "remediation": "", "confidence": "confirmed"},
    "requests": [{"method": "GET", "path": ["{{BaseURL}}/robots.txt"], "stop-at-first-match": True,
                  "matchers": [{"type": "status", "status": [200]},
                               {"type": "regex", "part": "body", "regex": [r"(?i)disallow:\s*/(admin|backup|private|secret|internal|config|api|\.git|db|staging|test)"]}],
                  "extractors": [{"type": "regex", "part": "body", "regex": [r"(?i)disallow:\s*(/\S*)"], "group": 1}]}]})

# WordPress additional
BUILTIN += [
    T("wp-backup-dirs", "WordPress backup directory listing", "high",
      ["/wp-content/updraft/", "/wp-content/ai1wm-backups/", "/wp-snapshots/", "/wp-content/backup-db/", "/wp-content/backups/",
       "/wp-content/uploads/backupbuddy_backups/", "/wp-content/uploads/wc-logs/", "/wp-content/uploads/sucuri/", "/wp-content/uploads/backwpup-*/"],
      regex=[r"(?i)<title>Index of /|Directory listing for /"], nohtml=False,
      fix="Disable directory listing and move backups outside the web root.", tags="wordpress,exposure"),
    T("wp-dir-listing", "WordPress directory listing", "medium",
      ["/wp-content/plugins/", "/wp-content/uploads/", "/wp-content/mu-plugins/", "/wp-includes/", "/wp-content/themes/", "/wp-content/languages/"],
      regex=[r"(?i)<title>Index of /|Directory listing for /"], nohtml=False, fix="Options -Indexes / autoindex off.", tags="wordpress,misconfig"),
    T("duplicator-installer", "Leftover Duplicator installer", "critical",
      ["/installer.php", "/installer-backup.php", "/installer-log.txt"], words=["Duplicator"], nohtml=False,
      fix="Delete installer files and archive backups from the web root.", tags="wordpress,exposure"),
    T("wp-readme-version", "WordPress readme.html discloses version", "low", ["/readme.html"],
      regex=[r"(?i)wordpress.*version\s+[\d.]+"], nohtml=False, fix="Delete readme.html.", tags="wordpress"),
    T("wp-license", "WordPress license.txt present", "info", ["/license.txt"], words=["WordPress - Web publishing software"], nohtml=False, tags="wordpress,recon"),
    T("wp-registration", "WordPress registration enabled", "low", ["/wp-login.php?action=register"],
      words=["Register For This Site", "Registration Form"], nohtml=False, conf="likely", fix="Disable open registration if not required.", tags="wordpress"),
    T("wp-cron-public", "wp-cron.php publicly reachable", "low", ["/wp-cron.php"], status=(200,), regex=[r"^$"], nohtml=False,
      fix="DISABLE_WP_CRON + real cron; block external access.", tags="wordpress", conf="likely"),
    T("xmlrpc-listmethods", "XML-RPC system.listMethods enabled", "medium", ["/xmlrpc.php"], method="POST",
      body='<?xml version="1.0"?><methodCall><methodName>system.listMethods</methodName><params></params></methodCall>',
      headers={"Content-Type": "text/xml"}, words=["wp.getUsersBlogs", "system.multicall"], cond="and",
      fix="Disable XML-RPC.", tags="wordpress"),
]

# ═══════════════════════ JWT Analyzer ═══════════════════════
JWT_WEAK = ["secret", "password", "123456", "admin", "changeme", "your-256-bit-secret", "test", "jwt",
            "null", "key", "supersecret", "my_secret_key", "secretkey", "jwtsecret", "s3cr3t", "1234",
            "qwerty", "letmein", "welcome", "root", "toor", "access", "token"]

def jwt_decode(tok):
    try:
        parts = tok.split(".")
        if len(parts) != 3: return None
        hdr = json.loads(base64.urlsafe_b64decode(parts[0] + "=" * (-len(parts[0]) % 4)))
        pld = json.loads(base64.urlsafe_b64decode(parts[1] + "=" * (-len(parts[1]) % 4)))
        return hdr, pld, parts[2]
    except Exception: return None

def jwt_hmac_verify(hdr, pld, sig, secret):
    try:
        msg = base64.urlsafe_b64encode(json.dumps(hdr, separators=(",", ":")).encode()).rstrip(b"=")
        msg += b"." + base64.urlsafe_b64encode(json.dumps(pld, separators=(",", ":")).encode()).rstrip(b"=")
        alg = hdr.get("alg", "HS256")
        h = {"HS256": hashlib.sha256, "HS384": hashlib.sha384, "HS512": hashlib.sha512}.get(alg)
        if not h: return False
        expected = base64.urlsafe_b64encode(hmac.new(secret.encode(), msg, h).digest()).rstrip(b"=").decode()
        return hmac.compare_digest(expected, sig)
    except Exception: return False

def mod_jwt(ctx, base, main):
    candidates = []
    for c in main.cookies:
        if "=" in c:
            val = c.split("=", 1)[1].strip().strip('"')
            if val.count(".") == 2 and val[0] != "{": candidates.append((f"cookie:{c.split('=',1)[0]}", val))
    for hname in ("authorization", "x-access-token", "x-auth-token", "x-token"):
        v = main.headers.get(hname, "")
        if v.lower().startswith("bearer "): candidates.append((f"header:{hname}", v[7:].strip()))
        elif v.count(".") == 2: candidates.append((f"header:{hname}", v.strip()))
    for m in re.finditer(r'eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}', main.body[:200000]):
        candidates.append(("body", m.group(0)))
    seen = set()
    for where, tok in candidates[:10]:
        if tok in seen: continue
        seen.add(tok)
        d = jwt_decode(tok)
        if not d: continue
        hdr, pld, sig = d
        alg = hdr.get("alg", "")
        if alg.lower() == "none":
            report(ctx, "jwt-alg-none", f"JWT with alg=none ({where})", "critical", base,
                   ev=tok[:40] + "...", fix="Reject alg=none; enforce signature.", tags=["jwt"]); continue
        if alg.startswith("HS"):
            weak = [s for s in JWT_WEAK if jwt_hmac_verify(hdr, pld, sig, s)]
            if weak:
                report(ctx, "jwt-weak-secret", f"JWT weak secret '{weak[0]}' ({where})", "critical", base,
                       ev=f"alg={alg} secret={weak[0]}", fix="Use a strong random 256-bit secret.", tags=["jwt"]); continue
        exp = pld.get("exp")
        if exp and exp < time.time():
            report(ctx, "jwt-expired", f"JWT expired ({where})", "info", base, ev=f"exp={exp}", tags=["jwt"])
        elif not exp:
            report(ctx, "jwt-no-exp", f"JWT without expiration ({where})", "low", base, fix="Always set exp.", conf="likely", tags=["jwt"])
        if any(k in pld for k in ("role", "admin", "isAdmin", "privileges")):
            report(ctx, "jwt-role-claim", f"JWT exposes role/admin claim ({where})", "info", base,
                   extracted=[json.dumps(pld)[:200]], tags=["jwt", "recon"])

# ═══════════════════════ SSRF Detection ═══════════════════════
SSRF_PARAMS = {"url", "uri", "link", "src", "source", "dest", "destination", "redirect", "redirect_uri",
               "return", "return_to", "next", "target", "callback", "webhook", "fetch", "load", "file",
               "path", "host", "hostname", "site", "feed", "rss", "proxy", "image", "img", "avatar",
               "continue", "goto", "out", "view", "reference", "ref", "domain", "port", "window",
               "u", "r", "q", "page", "open", "openUrl", "api", "endpoint", "data", "json"}

SSRF_PROBES = [
    ("http://169.254.169.254/latest/meta-data/", "AWS metadata"),
    ("http://metadata.google.internal/computeMetadata/v1/", "GCP metadata"),
    ("http://169.254.169.254/metadata/instance?api-version=2021-02-01", "Azure metadata"),
    ("http://127.0.0.1:22/", "localhost SSH"),
]
SSRF_MARKERS = [r"ami-id|instance-id|public-ipv4|security-credentials", r"\"project-id\"|\"service-accounts\"",
                r"\"compute\"|\"vmId\"", r"SSH-2\.0"]

def mod_ssrf(ctx, base, info):
    tested = 0
    for u, params in list(info["params"].items())[:15]:
        for p in params:
            if p.lower() not in SSRF_PARAMS: continue
            for payload, label in SSRF_PROBES[:2]:
                tested += 1
                if tested > 20: return
                r = ctx.cl.request("GET", f"{u}?{urllib.parse.urlencode({p: payload})}", timeout=8)
                if not r: continue
                for i, mk in enumerate(SSRF_MARKERS):
                    if re.search(mk, r.body):
                        report(ctx, "ssrf-confirmed", f"SSRF via '{p}' -> {label}", "critical", u, r=r,
                               ev=f"payload={payload}\n{str(r.body)[:200]}",
                               fix="Validate URLs against allowlist; block private IPs.", tags=["ssrf"]); break

# ═══════════════════════ CRLF Injection ═══════════════════════
def mod_crlf(ctx, base):
    payload = "%0d%0aX-NX-CRLF: injected"
    for u in [f"{base}/?q=test{payload}", f"{base}/test{payload}"]:
        r = ctx.cl.request("GET", u)
        if r and "x-nx-crlf" in r.headers:
            report(ctx, "crlf-injection", "CRLF header injection", "high", u, r=r, conf="likely",
                   ev="X-NX-CRLF reflected", fix="Sanitize CR/LF in headers.", tags=["crlf"]); return

# ═══════════════════════ Default Credentials ═══════════════════════
DEFAULT_CREDS = [("admin", "admin"), ("admin", "password"), ("admin", "admin123"), ("admin", "123456"),
                 ("root", "root"), ("root", "toor"), ("test", "test"), ("user", "user"),
                 ("admin", "changeme"), ("administrator", "administrator"), ("admin", "letmein")]
PANEL_PATHS = ["/admin/", "/admin/login", "/wp-admin/", "/administrator/", "/login", "/admin.php",
               "/phpmyadmin/", "/manager/html", "/console/", "/cpanel", "/webmail"]

def mod_default_creds(ctx, base):
    for p in PANEL_PATHS:
        r = ctx.cl.request("GET", base + p)
        if r and r.status == 401 and "www-authenticate" in r.headers:
            for u, pw in DEFAULT_CREDS[:6]:
                token = base64.b64encode(f"{u}:{pw}".encode()).decode()
                r2 = ctx.cl.request("GET", base + p, headers={"Authorization": "Basic " + token})
                if r2 and r2.status != 401:
                    report(ctx, "default-basic-auth", f"Default basic-auth: {u}:{pw}", "critical",
                           base + p, r=r2, ev=f"HTTP {r2.status}",
                           fix="Change default credentials immediately.", tags=["auth"]); return

# ═══════════════════════ Open Redirect Deep ═══════════════════════
REDIR_PARAMS = {"redirect", "url", "next", "return", "returnurl", "goto", "dest", "redir", "continue",
                "r", "u", "return_to", "redirect_uri", "target", "out", "view"}
REDIR_PAYLOADS = ["//example.org", "/\\example.org", "https:example.org", "////example.org",
                  "https://example.org\\@target.com", "/%09/example.org"]

def mod_open_redirect_deep(ctx, base, info):
    for u, params in list(info["params"].items())[:10]:
        for p in params:
            if p.lower() not in REDIR_PARAMS: continue
            for pl in REDIR_PAYLOADS[:4]:
                r = ctx.cl.request("GET", f"{u}?{urllib.parse.urlencode({p: pl})}")
                if not r or r.status not in (301, 302, 303, 307, 308): continue
                loc = r.headers.get("location", "")
                if "example.org" in loc and "target" not in loc:
                    report(ctx, "open-redirect", f"Open redirect via '{p}'", "medium", u, r=r,
                           ev=f"Location: {loc}", fix="Allowlist exact hosts.", tags=["redirect"]); break

# ═══════════════════════ Cloud Storage ═══════════════════════
CLOUD_PATTERNS = [
    (r"https?://([a-z0-9\-\.]+)\.s3[\.\-][a-z0-9\-]*\.amazonaws\.com", "s3"),
    (r"https?://s3[\.\-][a-z0-9\-]*\.amazonaws\.com/([a-z0-9\-\.]+)", "s3"),
    (r"https?://storage\.googleapis\.com/([a-z0-9\-_]+)", "gcs"),
    (r"https?://([a-z0-9\-_]+)\.blob\.core\.windows\.net", "azure"),
    (r"https?://([a-z0-9\-_]+)\.digitaloceanspaces\.com", "do"),
]

def mod_cloud_enum(ctx, base, main, info):
    blobs = [main.body]
    for u in list(info.get("scripts", []))[:5]:
        r = ctx.cl.request("GET", u)
        if r: blobs.append(r.body)
    buckets = defaultdict(set)
    for b in blobs:
        for pat, kind in CLOUD_PATTERNS:
            for m in re.finditer(pat, b):
                name = (m.group(1) or "").strip()
                if name and len(name) > 2: buckets[kind].add(name)
    for kind, names in buckets.items():
        for name in list(names)[:5]:
            url = {"s3": f"https://{name}.s3.amazonaws.com/", "gcs": f"https://storage.googleapis.com/{name}/",
                   "azure": f"https://{name}.blob.core.windows.net/", "do": f"https://{name}.digitaloceanspaces.com/"}.get(kind)
            if not url: continue
            r = ctx.cl.request("GET", url, ext=True)
            if r and r.status == 200 and ("<ListBucketResult" in r.body or "<EnumerationResults" in r.body):
                report(ctx, f"cloud-{kind}-listing", f"{kind.upper()} bucket {name} public listing",
                       "high", url, r=r, ev=r.body[:200], fix="Block public access.",
                       tags=["cloud", kind])

# ═══════════════════════ Cache Poisoning ═══════════════════════
def mod_cache_poison(ctx, base):
    marker = "nxcache" + "".join(random.choices(string.ascii_lowercase, k=8))
    headers = {"X-Forwarded-Host": f"{marker}.example", "X-Forwarded-Scheme": "http"}
    r1 = ctx.cl.request("GET", base + "/", headers=headers)
    if not r1: return
    if marker in r1.body or marker in r1.headers.get("location", ""):
        r2 = ctx.cl.request("GET", base + "/")
        if r2 and marker in r2.body:
            report(ctx, "cache-poison", "Cache poisoning (marker persisted)", "high", base, r=r2,
                   ev=f"marker={marker}", fix="Ignore untrusted X-Forwarded-*; Vary header.",
                   tags=["cache"])

# ═══════════════════════ Favicon Hash ═══════════════════════
def mod_favicon(ctx, base):
    r = ctx.cl.request("GET", base + "/favicon.ico")
    if not r or r.status != 200 or r.len < 10: return
    try:
        h = hashlib.md5(base64.b64encode(r.raw)).hexdigest()
        report(ctx, "favicon-hash", f"Favicon mmh3-md5: {h}", "info", base + "/favicon.ico",
               extracted=[f"md5:{h}"], tags=["recon", "fingerprint"])
    except Exception: pass

# ═══════════════════════ Log4Shell Reflection ═══════════════════════
def mod_log4shell(ctx, base):
    headers = {"X-Api-Version": "${jndi:ldap://127.0.0.1:1389/x}", "User-Agent": "${jndi:ldap://127.0.0.1:1389/x}"}
    r = ctx.cl.request("GET", base + "/", headers=headers)
    if r and ("jndi" in r.body.lower() or "ldap://127.0.0.1" in r.body):
        report(ctx, "log4shell-reflection", "Log4Shell payload reflected", "high", base, r=r, conf="tentative",
               ev=r.body[:200], fix="Upgrade Log4j to 2.17.1+.", tags=["log4j"])

# ═══════════════════════ WordPress Core ═══════════════════════
WP_PLUGINS = """akismet contact-form-7 elementor woocommerce wordpress-seo jetpack wpforms-lite classic-editor really-simple-ssl updraftplus wordfence
all-in-one-seo-pack litespeed-cache w3-total-cache wp-super-cache wp-fastest-cache redirection duplicate-post mailchimp-for-wp advanced-custom-fields
wp-mail-smtp easy-wp-smtp ninja-forms tablepress wp-file-manager duplicator all-in-one-wp-migration backup-backup backwpup insert-headers-and-footers
google-site-kit sucuri-scanner better-wp-security limit-login-attempts-reloaded loginizer wp-optimize autoptimize wp-smushit ewww-image-optimizer
shortpixel-image-optimiser wp-statistics google-analytics-for-wordpress the-events-calendar wp-google-maps social-warfare wp-gdpr-compliance
themegrill-demo-importer essential-addons-for-elementor-lite royal-elementor-addons forminator ultimate-member buddypress bbpress learnpress lifterlms
tutor wpdatatables seo-by-rank-math complianz-gdpr cookie-law-info woocommerce-payments elementor-pro revslider LayerSlider js_composer wp-automatic
contact-form-7-multi-step simple-file-list photo-gallery wp-polls wpdiscuz youzify userpro profile-builder user-registration wp-members
wp-user-avatar siteorigin-panels page-builder-sandwich kadence-blocks ultimate-addons-for-gutenberg astra-sites starter-templates one-click-demo-import
woocommerce-gateway-stripe woocommerce-services mailpoet newsletter wp-rocket wp-sitemap-page google-sitemap-generator regenerate-thumbnails
broken-link-checker query-monitor wp-crontrol health-check duplicate-page header-footer-elementor premium-addons-for-elementor
tinymce-advanced custom-post-type-ui safe-svg svg-support file-upload-for-contact-form-7 drag-and-drop-multiple-file-upload-contact-form-7
ajax-load-more wp-job-manager events-manager download-manager easy-digital-downloads give wp-pagenavi contact-form-7-honeypot
wpcf7-redirect contact-form-7-dynamic-text-extension wpforms wpforms-pro divi-builder fusion-builder avada et-pb""".split()

NS_MAP = {"wc": "woocommerce", "wc-admin": "woocommerce", "wc-analytics": "woocommerce", "wc-blocks": "woocommerce",
          "yoast": "wordpress-seo", "contact-form-7": "contact-form-7", "elementor": "elementor", "jetpack": "jetpack",
          "wpforms": "wpforms-lite", "rankmath": "seo-by-rank-math", "litespeed": "litespeed-cache", "wp-statistics": "wp-statistics",
          "redirection": "redirection", "updraftplus": "updraftplus", "mailchimp-for-wp": "mailchimp-for-wp",
          "akismet": "akismet", "tribe": "the-events-calendar", "buddypress": "buddypress", "bbp": "bbpress",
          "learnpress": "learnpress", "tutor": "tutor", "really-simple-ssl": "really-simple-ssl", "complianz": "complianz-gdpr",
          "forminator": "forminator", "ultimate-member": "ultimate-member", "wordfence": "wordfence",
          "better-wp-security": "better-wp-security", "ninja-forms": "ninja-forms", "wpforms": "wpforms-lite"}

WP_DB_RAW = [
    ("plugin", "wp-file-manager", "Unauthenticated arbitrary file upload / RCE", "CVE-2020-25213", "critical", "6.9", None),
    ("plugin", "duplicator", "Unauthenticated arbitrary file download", "CVE-2020-11738", "high", "1.3.28", None),
    ("plugin", "wp-gdpr-compliance", "Unauthenticated privilege escalation via options update", "CVE-2018-19207", "high", "1.4.3", None),
    ("plugin", "social-warfare", "Unauthenticated stored XSS / RCE", "CVE-2019-9978", "critical", "3.5.3", None),
    ("plugin", "contact-form-7", "Unrestricted file upload (filename handling)", "CVE-2020-35489", "critical", "5.3.2", None),
    ("plugin", "wp-fastest-cache", "Unauthenticated SQL injection", "CVE-2023-6063", "high", "1.2.2", None),
    ("plugin", "really-simple-ssl", "Authentication bypass", "CVE-2024-10924", "critical", "9.1.2", "9.0.0"),
    ("plugin", "essential-addons-for-elementor-lite", "Unauthenticated priv esc (password reset)", "CVE-2023-32243", "critical", "5.7.2", None),
    ("plugin", "backup-backup", "Unauthenticated RCE", "CVE-2023-6553", "critical", "1.3.8", None),
    ("plugin", "royal-elementor-addons", "Unauthenticated arbitrary file upload", "CVE-2023-5360", "critical", "1.3.79", None),
    ("plugin", "litespeed-cache", "Privilege escalation via weak hash", "CVE-2024-28000", "critical", "6.4", None),
    ("plugin", "themegrill-demo-importer", "Unauthenticated DB wipe / auth bypass", "CVE-2020-8772", "critical", "1.6.3", None),
    ("plugin", "forminator", "Unauthenticated arbitrary file upload", "CVE-2023-4596", "critical", "1.25.0", None),
    ("plugin", "ultimate-member", "Privilege escalation via registration", "CVE-2023-3460", "critical", "2.6.7", None),
    ("plugin", "wp-automatic", "Unauthenticated SQL injection", "CVE-2024-27956", "critical", "3.92.1", None),
    ("plugin", "woocommerce-payments", "Authentication bypass (admin impersonation)", "CVE-2023-28121", "critical", "5.6.2", "4.8.0"),
    ("plugin", "updraftplus", "Backup download by low-priv users", "CVE-2022-0633", "high", "1.22.3", None),
    ("plugin", "elementor", "DOM-based XSS", "CVE-2022-29455", "medium", "3.5.5", None),
]

def vparts(v): return [int(x) for x in re.findall(r"\d+", str(v))[:5]]

def vcmp(a, b):
    x, y = vparts(a), vparts(b)
    n = max(len(x), len(y)); x += [0] * (n - len(x)); y += [0] * (n - len(y))
    return (x > y) - (x < y)

def affects(r, ver):
    if r.get("from"):
        c = vcmp(ver, r["from"])
        if c < 0 or (c == 0 and not r.get("from_incl", True)): return False
    if r.get("to"):
        c = vcmp(ver, r["to"])
        if c > 0 or (c == 0 and not r.get("to_incl", True)): return False
    return True

def _sev(score, fallback="medium"):
    if score is None: return fallback if fallback in SEVS else "medium"
    return "critical" if score >= 9 else "high" if score >= 7 else "medium" if score >= 4 else "low"

def load_wordfence(path, db):
    data = json.load(open(path, encoding="utf-8"))
    n = 0
    for v in (data.values() if isinstance(data, dict) else data):
        cve, score = v.get("cve"), (v.get("cvss") or {}).get("score")
        for sw in v.get("software", []):
            typ, slug = sw.get("type"), sw.get("slug")
            if typ not in ("plugin", "theme", "core"): continue
            key = ("core", "wordpress") if typ == "core" else (typ, slug)
            for rng in (sw.get("affected_versions") or {}).values():
                fv, tv = rng.get("from_version"), rng.get("to_version")
                db.setdefault(key, []).append({"id": cve or v.get("id"), "title": v.get("title", ""), "cve": cve, "score": score,
                    "severity": _sev(score), "from": None if fv in (None, "*") else fv, "from_incl": rng.get("from_inclusive", True),
                    "to": None if tv in (None, "*") else tv, "to_incl": rng.get("to_inclusive", True),
                    "fixed": (sw.get("patched_versions") or [None])[0]}); n += 1
    out(dim(f"[wp-db] Wordfence feed: {n} version ranges"))

def build_wpdb(a):
    db = {}
    for typ, slug, title, cve, sev, fixed, frm in WP_DB_RAW:
        db.setdefault((typ, slug), []).append({"id": cve, "title": title, "cve": cve, "severity": sev,
            "from": frm, "from_incl": True, "to": fixed, "to_incl": False, "fixed": fixed})
    if getattr(a, "wp_db", None):
        d = json.load(open(a.wp_db, encoding="utf-8"))
        for slug, recs in d.get("plugins", {}).items(): db.setdefault(("plugin", slug), []).extend(recs)
        for slug, recs in d.get("themes", {}).items(): db.setdefault(("theme", slug), []).extend(recs)
        db.setdefault(("core", "wordpress"), []).extend(d.get("core", []))
    if getattr(a, "wf_feed", None): load_wordfence(a.wf_feed, db)
    return db

WPS_CACHE = os.path.join(os.path.expanduser("~"), ".nullx", "wpscan_cache.json")
_wps_lock, _wps_warned = threading.Lock(), [False]

def wpscan_api(ctx, typ, slug, ver):
    tok = getattr(ctx.args, "wpscan_token", None) or os.environ.get("WPSCAN_API_TOKEN")
    if not tok: return []
    key = f"{typ}:{slug}:{ver if typ == 'core' else ''}"
    with _wps_lock:
        try: cache = json.load(open(WPS_CACHE))
        except Exception: cache = {}
        if key in cache and time.time() - cache[key]["ts"] < 86400: return cache[key]["recs"]
        path = {"plugin": "plugins/" + slug, "theme": "themes/" + slug, "core": "wordpresses/" + re.sub(r"\D", "", ver)}[typ]
        r = ctx.cl.request("GET", "https://wpscan.com/api/v3/" + path, headers={"Authorization": "Token token=" + tok}, ext=True, timeout=20)
        if not r or r.status != 200:
            if r and r.status in (403, 429) and not _wps_warned[0]:
                _wps_warned[0] = True; out(dim("[wpscan] API quota reached/token rejected"))
            return []
        recs = []
        try:
            data = json.loads(r.body); entry = data.get(slug) or next(iter(data.values()), {})
            for v in entry.get("vulnerabilities", []):
                cves = (v.get("references") or {}).get("cve") or []
                cve = (cves[0] if str(cves[0]).startswith("CVE") else "CVE-" + str(cves[0])) if cves else None
                cv = v.get("cvss") or {}
                recs.append({"id": cve or "WPVDB-" + str(v.get("id")), "title": v.get("title", ""), "cve": cve,
                             "score": float(cv["score"]) if cv.get("score") else None,
                             "severity": str(cv.get("severity", "medium")).lower(), "from": v.get("introduced_in"),
                             "from_incl": True, "to": v.get("fixed_in"), "to_incl": False, "fixed": v.get("fixed_in")})
        except Exception: return []
        cache[key] = {"ts": time.time(), "recs": recs}
        try:
            os.makedirs(os.path.dirname(WPS_CACHE), exist_ok=True); json.dump(cache, open(WPS_CACHE, "w"))
        except Exception: pass
        return recs

def wp_report_vulns(ctx, typ, slug, ver, url):
    recs = list(ctx.wpdb.get((typ, slug), [])) + wpscan_api(ctx, typ, slug, ver)
    seen = set()
    for r in recs:
        if not affects(r, ver) or (r.get("id"), r.get("title")) in seen: continue
        seen.add((r.get("id"), r.get("title")))
        cve = r.get("cve")
        report(ctx, r.get("id") or "wp-vuln", f"{slug} {ver}: {r.get('title', '')}" + (f" ({cve})" if cve and cve != r.get("id") else ""),
               _sev(r.get("score"), r.get("severity", "medium")), url, desc=r.get("title", ""),
               fix=(f"Update {slug} to {r['fixed']} or later." if r.get("fixed") else f"No fixed release known — remove/replace {slug}."),
               conf="likely", ev=f"{typ} {slug} version {ver} (detected)", tags=["wordpress", typ, "cve"])

def is_wordpress(ctx, base, main):
    if re.search(r"/wp-content/|/wp-includes/|wp-json|name=[\"']generator[\"'][^>]*WordPress", main.body, re.I) or "api.w.org" in main.headers.get("link", ""):
        return True
    r = ctx.cl.request("GET", base + "/wp-login.php")
    return bool(r and r.status == 200 and "user_login" in r.body)

def wp_core_version(ctx, base, main):
    m = re.search(r'name=["\']generator["\'][^>]*content=["\']WordPress ([\d.]+)', main.body, re.I) or re.search(r'content=["\']WordPress ([\d.]+)["\'][^>]*name=["\']generator', main.body, re.I)
    if m: return m.group(1), "meta generator"
    for path, pat, src in (("/feed/", r"<generator>https?://wordpress\.org/\?v=([\d.]+)", "RSS feed"),
                           ("/readme.html", r"[Vv]ersion\s+([\d.]+)", "readme.html"),
                           ("/wp-links-opml.php", r'generator="WordPress/([\d.]+)"', "OPML")):
        r = ctx.cl.request("GET", base + path)
        if r and r.status == 200:
            m = re.search(pat, r.body)
            if m: return m.group(1), src
    m = re.search(r"/wp-includes/(?:js|css)/[^\"']+\?ver=(\d+\.\d+(?:\.\d+)?)", main.body)
    return (m.group(1), "asset ?ver= (low confidence)") if m else (None, None)

def wp_enum_assets(ctx, base, main, info):
    plugins, themes = {}, {}
    blob = main.body
    for u in list(info.get("scripts", []))[:20]: blob += "\n" + u
    for m in re.finditer(r"/wp-content/plugins/([A-Za-z0-9_\-]+)/([^\"'\s>)]*)", blob):
        slug, rest = m.group(1), m.group(2); v = re.search(r"[?&]ver=(\d[\w.\-]*)", rest)
        e = plugins.setdefault(slug, {"ver": None, "src": "passive"})
        if v and not e["ver"]: e["ver"], e["src"] = v.group(1), "asset ?ver="
    for m in re.finditer(r"/wp-content/themes/([A-Za-z0-9_\-]+)/", blob): themes.setdefault(m.group(1), {"ver": None, "src": "passive"})
    r = ctx.cl.request("GET", base + "/wp-json/")
    if r and r.status == 200:
        try:
            for ns in json.loads(r.body).get("namespaces", []):
                slug = NS_MAP.get(ns.split("/")[0])
                if slug: plugins.setdefault(slug, {"ver": None, "src": "REST ns"})
        except Exception: pass
    if ctx.args.profile != "quick" and not getattr(ctx.args, "wp_no_active", False):
        slugs = list(dict.fromkeys(WP_PLUGINS + ([l.strip() for l in open(ctx.args.wp_plugins_file, encoding="utf-8", errors="ignore") if l.strip()] if getattr(ctx.args, "wp_plugins_file", None) else [])))
        rnd = ctx.cl.request("GET", base + "/wp-content/plugins/nx" + "".join(random.choices(string.ascii_lowercase, k=9)) + "/")
        base404 = rnd.status if rnd else 404
        def probe_slug(slug):
            if slug in plugins and plugins[slug]["src"] == "readme.txt": return
            r = ctx.cl.request("GET", f"{base}/wp-content/plugins/{slug}/readme.txt")
            if r and r.status == 200 and re.search(r"(?im)^===\s*.+?\s*===|^stable tag:", r.body[:3000]):
                e = plugins.setdefault(slug, {"ver": None, "src": "active"}); e["src"] = "active"
            else:
                d = ctx.cl.request("GET", f"{base}/wp-content/plugins/{slug}/")
                if d and d.status in (200, 403) and base404 not in (200, 403): plugins.setdefault(slug, {"ver": None, "src": "active (dir exists)"})
        with ThreadPoolExecutor(max_workers=ctx.args.threads) as ex: list(ex.map(probe_slug, slugs))
    def fill_plugin(slug):
        r = ctx.cl.request("GET", f"{base}/wp-content/plugins/{slug}/readme.txt")
        if r and r.status == 200:
            m = re.search(r"(?im)^stable tag:\s*([\w.\-]+)", r.body)
            if m and m.group(1).lower() != "trunk": plugins[slug]["ver"], plugins[slug]["src"] = m.group(1), "readme.txt"
    with ThreadPoolExecutor(max_workers=ctx.args.threads) as ex: list(ex.map(fill_plugin, list(plugins)))
    def fill_theme(slug):
        r = ctx.cl.request("GET", f"{base}/wp-content/themes/{slug}/style.css")
        if r and r.status == 200:
            m = re.search(r"(?im)^\s*\**\s*Version:\s*([\w.\-]+)", r.body)
            if m: themes[slug]["ver"], themes[slug]["src"] = m.group(1), "style.css"
            t = re.search(r"(?im)^\s*\**\s*Template:\s*([\w\-]+)", r.body)
            if t and t.group(1) not in themes: themes[t.group(1)] = {"ver": None, "src": "parent theme"}
    for slug in list(themes): fill_theme(slug)
    for slug in list(themes):
        if themes[slug]["src"] == "parent theme": fill_theme(slug)
    return plugins, themes

def mod_wordpress(ctx, base, main, info):
    if not is_wordpress(ctx, base, main): return
    out(dim("  wordpress detected"))
    report(ctx, "wordpress-detected", "WordPress detected", "info", base, tags=["wordpress", "recon"])
    ver, src = wp_core_version(ctx, base, main)
    if ver:
        if "low" not in src:
            report(ctx, "wp-version-disclosed", f"WordPress version: {ver} ({src})", "low", base,
                   fix="Remove generator/readme/feed version info.", tags=["wordpress"])
        wp_report_vulns(ctx, "core", "wordpress", ver, base)
        if not ctx.args.no_cve: mod_cve(ctx, base, {"wordpress": (ver, src)})
        lr = ctx.cl.request("GET", "https://api.wordpress.org/core/version-check/1.7/", ext=True, timeout=10)
        try:
            latest = json.loads(lr.body)["offers"][0]["current"]
            if vparts(ver)[:2] < vparts(latest)[:2]:
                report(ctx, "wp-core-outdated", f"WordPress {ver} outdated (latest {latest})", "medium", base,
                       fix="Update WordPress core.", conf="likely", tags=["wordpress"])
        except Exception: pass
    plugins, themes = wp_enum_assets(ctx, base, main, info)
    lst = [f"{k} {v['ver'] or '?'} ({v['src']})" for k, v in sorted(plugins.items())]
    if lst: report(ctx, "wp-plugins-detected", f"{len(lst)} WordPress plugins detected", "info", base, extracted=lst, tags=["wordpress", "recon"])
    tl = [f"{k} {v['ver'] or '?'} ({v['src']})" for k, v in sorted(themes.items())]
    if tl: report(ctx, "wp-themes-detected", f"{len(tl)} WordPress themes detected", "info", base, extracted=tl, tags=["wordpress", "recon"])
    for slug, e in plugins.items():
        if e["ver"]:
            wp_report_vulns(ctx, "plugin", slug, e["ver"], f"{base}/wp-content/plugins/{slug}/")
            ar = ctx.cl.request("GET", f"https://api.wordpress.org/plugins/info/1.0/{slug}.json", ext=True, timeout=8)
            try:
                lv = json.loads(ar.body)["version"]
                if vcmp(e["ver"], lv) < 0:
                    report(ctx, "wp-plugin-outdated", f"Plugin {slug} {e['ver']} outdated (latest {lv})", "low",
                           f"{base}/wp-content/plugins/{slug}/", fix=f"Update {slug}.", conf="likely", tags=["wordpress", "plugin"])
            except Exception: pass
        else:
            report(ctx, "wp-plugin-version-unknown", f"Plugin {slug}: version not detectable", "info",
                   f"{base}/wp-content/plugins/{slug}/", tags=["wordpress", "plugin"])
    for slug, e in themes.items():
        if e["ver"]: wp_report_vulns(ctx, "theme", slug, e["ver"], f"{base}/wp-content/themes/{slug}/")
    users = []
    r = ctx.cl.request("GET", base + "/wp-json/wp/v2/users?per_page=100")
    if r and r.status == 200:
        try: users = [f"{u.get('slug')} (id {u.get('id')})" for u in json.loads(r.body) if isinstance(u, dict)]
        except Exception: pass
    if not users:
        for i in range(1, 6):
            r = ctx.cl.request("GET", f"{base}/?author={i}")
            m = re.search(r"/author/([^/]+)/?", (r.headers.get("location", "") if r else ""))
            if m: users.append(f"{m.group(1)} (id {i})")
    if users:
        report(ctx, "wp-user-enum", f"{len(users)} WordPress users enumerable", "medium", base,
               extracted=users[:30], fix="Disable users REST route for anon.", tags=["wordpress"])
        if any(u.startswith("admin ") for u in users):
            report(ctx, "wp-default-admin", "Default 'admin' username exists", "low", base,
                   fix="Rename/remove 'admin' account.", tags=["wordpress"])
    x = ctx.cl.request("POST", base + "/xmlrpc.php", headers={"Content-Type": "text/xml"},
                       body='<?xml version="1.0"?><methodCall><methodName>system.listMethods</methodName><params></params></methodCall>')
    if x and x.status == 200 and "<methodResponse>" in x.body:
        if "wp.getUsersBlogs" in x.body or "system.multicall" in x.body:
            report(ctx, "wp-xmlrpc-enabled", "XML-RPC enabled (multicall: brute-force amp)", "medium", base + "/xmlrpc.php", r=x,
                   fix="Disable XML-RPC.", tags=["wordpress"])
        if "pingback.ping" in x.body:
            report(ctx, "wp-xmlrpc-pingback", "XML-RPC pingback.ping available (SSRF/DDoS)", "low", base + "/xmlrpc.php", r=x,
                   fix="Disable pingbacks.", conf="likely", tags=["wordpress"])
    c = ctx.cl.request("GET", base + "/wp-cron.php")
    if c and c.status == 200 and len(c.body) < 5:
        report(ctx, "wp-cron-public", "wp-cron.php publicly reachable", "low", base + "/wp-cron.php", r=c,
               conf="likely", fix="DISABLE_WP_CRON + real cron.", tags=["wordpress"])
    for path, pat, sev, name in (("/wp-admin/install.php", r'(?is)id="setup".*Site Title|Install WordPress', "critical", "WordPress installer exposed — takeover possible"),
                                 ("/wp-admin/setup-config.php", r"(?i)database name|Let.s go", "high", "WordPress setup-config reachable")):
        r = ctx.cl.request("GET", base + path)
        if r and r.status == 200 and re.search(pat, r.body) and "already installed" not in r.body.lower():
            report(ctx, "wp-installer-exposed" if "install" in path else "wp-setup-config", name, sev, base + path, r=r,
                   fix="Finish/remove the installation immediately.", tags=["wordpress"])
    # backup check
    for p in ["/wp-config.php.bak", "/wp-config.php~", "/wp-config.bak", "/wp-config.old", "/wp-config.php.swp", "/wp-config.txt"]:
        r = ctx.cl.request("GET", base + p)
        if r and r.status == 200 and ("DB_PASSWORD" in r.body or "DB_NAME" in r.body):
            report(ctx, "wp-config-leak", f"WordPress config exposed: {p}", "critical", base + p, r=r,
                   ev=r.body[:200], fix="Remove backup; rotate DB password.", tags=["wordpress", "exposure"]); break

# ═══════════════════════ JS Analysis ═══════════════════════
SECRETS = [
    (r"AKIA[0-9A-Z]{16}", "AWS Access Key ID"),
    (r"AIza[0-9A-Za-z_\-]{35}", "Google API key"),
    (r"sk_live_[0-9a-zA-Z]{20,}", "Stripe live secret key"),
    (r"sk_test_[0-9a-zA-Z]{20,}", "Stripe test key"),
    (r"xox[baprs]-[0-9A-Za-z\-]{10,}", "Slack token"),
    (r"gh[pousr]_[A-Za-z0-9]{36}", "GitHub token"),
    (r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----", "Private key"),
    (r"\b\d{8,10}:AA[A-Za-z0-9_\-]{33}\b", "Telegram bot token"),
    (r"SG\.[A-Za-z0-9_\-]{16,}\.[A-Za-z0-9_\-]{16,}", "SendGrid API key"),
    (r"\bSK[0-9a-f]{32}\b", "Twilio API key"),
    (r"key-[0-9a-f]{32}", "Mailgun API key"),
    (r"AAAA[A-Za-z0-9_\-]{7}:APA91b[A-Za-z0-9_\-]{100,}", "Firebase server key"),
    (r"(?i)(api[_-]?key|secret|passwd|password)\s*[:=]\s*[\"'][A-Za-z0-9/+_\-]{12,}[\"']", "Hard-coded credential (generic)"),
]
EP_RE = re.compile(r"""["'`](/(?:api|v\d+|rest|graphql|admin|internal|auth|oauth|user|users|account|private|manage)[A-Za-z0-9_\-./{}:?=&%]*)["'`]""")
INT_RE = re.compile(r"https?://([A-Za-z0-9.\-]+\.(?:internal|local|corp|lan|dev|staging|stage|test|qa|uat)\b[A-Za-z0-9.\-]*)", re.I)
S3_RE = re.compile(r"([a-z0-9][a-z0-9.\-]{2,62})\.s3[.\-](?:[a-z0-9\-]+\.)?amazonaws\.com")

def mod_js(ctx, base, main, info):
    blobs = [(base + "/ (inline)", main.body)]
    for u in list(info["scripts"])[:15]:
        r = ctx.cl.request("GET", u, follow=True)
        if r and r.status == 200:
            blobs.append((u, r.body))
            m = ctx.cl.request("GET", u + ".map")
            if m and m.status == 200 and '"sources"' in m.body[:4000]:
                report(ctx, "sourcemap-exposed", "JS source map exposed", "low", u + ".map", r=m,
                       fix="Do not publish .map files.", tags=["js", "exposure"])
    eps, ints, buckets = set(), set(), set()
    for where, txt in blobs:
        for pat, name in SECRETS:
            for m in re.finditer(pat, txt):
                s = m.group(0)
                report(ctx, "js-secret-" + re.sub(r"\W+", "-", name.lower()), f"{name} in JS",
                       "high" if "generic" in name else "critical", where,
                       ev=s[:6] + "…[redacted]", fix="Rotate credential; move server-side.",
                       conf="likely" if "generic" in name else "confirmed", tags=["js", "secrets"]); break
        eps.update(EP_RE.findall(txt)); ints.update(INT_RE.findall(txt))
        for m in S3_RE.finditer(txt):
            if m.group(1): buckets.add(m.group(1))
    if eps:
        report(ctx, "js-endpoints", f"{len(eps)} API endpoints in JS", "info", base,
               extracted=sorted(eps)[:100], tags=["js", "recon"])
    if ints:
        report(ctx, "js-internal-hosts", "Internal/staging hostnames in JS", "low", base,
               extracted=sorted(ints)[:50], tags=["js", "recon"], conf="likely",
               fix="Avoid shipping internal hostnames.")
    for b in sorted(buckets)[:5]:
        report(ctx, "s3-referenced", f"S3 bucket referenced: {b}", "info", base, extracted=[b],
               tags=["js", "cloud", "recon"])
    if re.search(r"(?i)(traceback \(most recent|fatal error:|stack trace:|at [\w.$]+\([\w.]+\.java:\d+\))", main.body):
        report(ctx, "verbose-error", "Verbose error / stack trace", "low", base, r=main,
               fix="Disable debug output.", conf="likely")

# ═══════════════════════ Parameter Checks ═══════════════════════
DB_ERR = re.compile(r"you have an error in your sql syntax|warning: mysqli?|unclosed quotation mark|quoted string not properly terminated|pg_query\(\)|postgresql.{0,30}error|sqlite3?\.\w*error|ora-\d{5}|odbc.{0,20}driver|sqlstate\[", re.I)

def mod_params(ctx, base, info, maxn=25):
    tests = {(u, p) for u, ps in info["params"].items() for p in ps}
    tests |= {(base + "/", "q"), (base + "/", "s")}
    for u, p in sorted(tests)[:maxn]:
        def g(v): return ctx.cl.request("GET", f"{u}?{urllib.parse.urlencode({p: v})}")
        rid = "".join(random.choices(string.ascii_lowercase, k=5))
        mk = f"nx{rid}\"'<z>"
        r = g(mk)
        if r and "html" in r.headers.get("content-type", "html") and mk in r.body:
            i = r.body.find(mk)
            report(ctx, "reflected-xss", f"Reflected input unencoded: '{p}'", "high", u, r=r, conf="likely",
                   ev=r.body[max(0, i - 40):i + 80], fix="Context-aware encoding + CSP.", tags=["xss"])
        r = g("nx" + rid + "{{1337*7}}nx")
        if r and f"nx{rid}9359nx" in r.body:
            report(ctx, "ssti-probable", f"Template expression evaluated: '{p}'", "high", u, r=r, conf="likely",
                   ev="{{1337*7}} -> 9359", fix="Never render input as template.", tags=["ssti"])
        b0, r = g("1"), g("1'")
        if r and b0 and DB_ERR.search(r.body) and not DB_ERR.search(b0.body):
            m = DB_ERR.search(r.body)
            report(ctx, "sqli-error-based", f"DB error triggered: '{p}'", "high", u, r=r, conf="likely",
                   ev=r.body[max(0, m.start() - 40):m.end() + 100], fix="Parameterized queries.", tags=["sqli"])

def mod_waf(ctx, base, main):
    h = (main.hdr_text + " ".join(main.cookies)).lower()
    sig = {"Cloudflare": "cf-ray", "Sucuri": "x-sucuri", "Akamai": "akamai", "Imperva": "incap_ses",
           "AWS CloudFront": "x-amz-cf-id", "Fastly": "x-served-by", "F5 BIG-IP": "bigip"}
    f = [n for n, s in sig.items() if s in h]
    if f: report(ctx, "waf-cdn", "CDN/WAF detected: " + ", ".join(f), "info", base, tags=["recon"])

# ═══════════════════════ Content / DNS / Email / Ports ═══════════════════════
def doh(ctx, name, rtype):
    r = ctx.cl.request("GET", "https://cloudflare-dns.com/dns-query?name=%s&type=%s" % (urllib.parse.quote(name), rtype),
                       headers={"Accept": "application/dns-json"}, ext=True, timeout=8)
    try: return [a["data"] for a in json.loads(r.body).get("Answer", [])]
    except Exception: return []

def is_ip(h): return bool(re.match(r"^\d+\.\d+\.\d+\.\d+$", h or "")) or h == "localhost"

def vt(v): return tuple(int(x) for x in re.findall(r"\d+", v)[:3]) or (0,)

def mod_tls(ctx, host, port=443):
    base = f"https://{host}:{port}"
    try:
        c = ssl.create_default_context()
        with socket.create_connection((host, port), timeout=8) as s:
            with c.wrap_socket(s, server_hostname=host) as ss:
                cert, ver = ss.getpeercert(), ss.version()
    except ssl.SSLCertVerificationError as e:
        report(ctx, "tls-invalid-cert", "Invalid TLS certificate", "high", base, desc=str(e.verify_message),
               fix="Install a valid chain.", conf="confirmed"); return
    except Exception: return
    days = int((ssl.cert_time_to_seconds(cert["notAfter"]) - time.time()) / 86400)
    if days < 0: report(ctx, "tls-expired", "TLS certificate expired", "critical", base, fix="Renew.")
    elif days < 15: report(ctx, "tls-expiring", f"TLS expires in {days} days", "medium", base, fix="Automate renewal.")
    if ver in ("TLSv1", "TLSv1.1"): report(ctx, "tls-old-protocol", f"Negotiated {ver}", "medium", base, fix="Allow TLS 1.2+ only.")
    for label, v in (("TLS 1.0", ssl.TLSVersion.TLSv1), ("TLS 1.1", ssl.TLSVersion.TLSv1_1)):
        try:
            c2 = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            c2.check_hostname = False; c2.verify_mode = ssl.CERT_NONE
            c2.minimum_version = v; c2.maximum_version = v
            try: c2.set_ciphers("ALL:@SECLEVEL=0")
            except Exception: pass
            with socket.create_connection((host, port), timeout=4) as s:
                with c2.wrap_socket(s, server_hostname=host):
                    report(ctx, "tls-legacy-" + label[-3:].replace(".", ""), f"Server accepts {label}", "medium", base,
                           fix="Disable legacy TLS.")
        except Exception: pass

HDRS = [("strict-transport-security", "medium", "Missing HSTS", "Add HSTS: max-age=31536000; includeSubDomains"),
        ("content-security-policy", "low", "Missing Content-Security-Policy", "Define restrictive CSP."),
        ("x-content-type-options", "low", "Missing X-Content-Type-Options", "Add nosniff."),
        ("referrer-policy", "info", "Missing Referrer-Policy", "Add strict-origin-when-cross-origin"),
        ("permissions-policy", "info", "Missing Permissions-Policy", "Add Permissions-Policy.")]

def mod_headers(ctx, base, main):
    h = main.headers
    for key, sev, name, fix in HDRS:
        if key not in h and not (key == "strict-transport-security" and not base.startswith("https")):
            report(ctx, "hdr-" + key, name, sev, base, fix=fix, r=main, tags=["headers"])
    csp = h.get("content-security-policy", "")
    for bad in ("unsafe-inline", "unsafe-eval"):
        if bad in csp:
            report(ctx, "csp-" + bad, f"CSP allows '{bad}'", "low", base, ev=csp[:200], fix="Use nonces/hashes.", r=main, tags=["headers"])
    if "x-frame-options" not in h and "frame-ancestors" not in csp:
        report(ctx, "clickjacking", "Clickjacking protection missing", "low", base,
               fix="X-Frame-Options: DENY or CSP frame-ancestors.", r=main, tags=["headers"], conf="likely")
    for lh in ("server", "x-powered-by", "x-aspnet-version", "x-generator", "x-drupal-cache", "x-runtime"):
        if re.search(r"\d", h.get(lh, "")):
            report(ctx, "version-leak-" + lh, f"Version disclosed via {lh}", "info", base,
                   ev=f"{lh}: {h[lh]}", fix="Hide version banners.", r=main, tags=["headers", "recon"])
    for c in main.cookies:
        name, low = c.split("=")[0].strip(), c.lower()
        miss = [x for x, k in (("HttpOnly", "httponly"), ("Secure", "secure"), ("SameSite", "samesite"))
                if k not in low and not (k == "secure" and not base.startswith("https"))]
        if miss:
            sens = bool(re.search(r"sess|token|auth|jwt|sid", name, re.I))
            report(ctx, f"cookie-{name}", f"Cookie '{name}' missing {', '.join(miss)}", "low" if sens else "info", base,
                   fix="Set HttpOnly; Secure; SameSite=Lax.", r=main, tags=["cookies"])
    if base.startswith("https://"):
        r = ctx.cl.request("GET", "http://" + base[8:], timeout=6)
        if r and not (r.status in (301, 302, 307, 308) and r.headers.get("location", "").startswith("https")):
            report(ctx, "no-https-redirect", "HTTP does not redirect to HTTPS", "low", "http://" + base[8:], r=r,
                   fix="Force 301 to HTTPS.")

def mod_cors_misc(ctx, base, main):
    host = urllib.parse.urlparse(base).hostname
    for label, o in (("reflect", "https://evil.example"), ("null", "null"), ("suffix", f"https://{host}.evil.example")):
        r = ctx.cl.request("GET", base + "/", headers={"Origin": o})
        if not r: continue
        a, cr = r.headers.get("access-control-allow-origin", ""), r.headers.get("access-control-allow-credentials", "").lower() == "true"
        if a == o and cr:
            report(ctx, f"cors-{label}-creds", f"CORS reflects Origin ({label}) with credentials", "high", base + "/",
                   ev=f"ACAO: {a}; ACAC: true", r=r, fix="Strict origin allowlist.", tags=["cors"]); break
        if a == o:
            report(ctx, f"cors-{label}", f"CORS reflects Origin ({label})", "medium", base + "/",
                   ev=f"ACAO: {a}", r=r, fix="Strict origin allowlist.", tags=["cors"]); break
    r = ctx.cl.request("OPTIONS", base + "/")
    if r:
        allow = (r.headers.get("allow", "") + "," + r.headers.get("access-control-allow-methods", "")).upper()
        bad = [m for m in ("PUT", "DELETE", "CONNECT") if m in allow]
        if bad: report(ctx, "risky-methods", "Risky HTTP methods: " + ", ".join(bad), "low", base + "/", r=r,
                       fix="Disable unused methods.", conf="likely")
    r = ctx.cl.request("TRACE", base + "/")
    if r and r.status == 200 and "TRACE" in r.body.upper()[:200]:
        report(ctx, "trace-enabled", "HTTP TRACE enabled", "low", base + "/", r=r, fix="TraceEnable off.")
    mk = "nx-" + "".join(random.choices(string.ascii_lowercase, k=8)) + ".example"
    r = ctx.cl.request("GET", base + "/", headers={"X-Forwarded-Host": mk})
    if r and (mk in r.body or mk in r.headers.get("location", "")):
        report(ctx, "host-header-reflect", "X-Forwarded-Host reflected", "medium", base + "/", r=r, conf="likely",
               ev=f"reflected: {mk}", fix="Ignore untrusted forwarding headers.", tags=["host-header"])

TAKEOVER = {"github.io": "There isn't a GitHub Pages site here", "herokuapp.com": "No such app",
            "s3.amazonaws.com": "NoSuchBucket", "azurewebsites.net": "404 Web Site not found",
            "netlify.app": "Not Found - Request ID", "ghost.io": "The thing you were looking for is no longer here",
            "surge.sh": "project not found", "bitbucket.io": "Repository not found", "readme.io": "Project doesnt exist",
            "helpscoutdocs.com": "No settings were found", "wordpress.com": "doesn’t exist", "freshdesk.com": "There is no helpdesk here",
            "zendesk.com": "Oops, this help center no longer exists", "cargo.site": "404 Not Found",
            "fastly.net": "Fastly error: unknown domain", "pantheonsite.io": "The gods are wise, but do not know of the site",
            "tumblr.com": "There's nothing here.", "smugmug.com": "Page Not Found", "ngrok.io": "Tunnel .* not found"}

def mod_takeover(ctx, host):
    if is_ip(host): return
    for cn in doh(ctx, host, "CNAME")[:1]:
        cn = cn.rstrip(".")
        try: socket.gethostbyname(cn); live = True
        except Exception: live = False
        if not live:
            report(ctx, "dangling-cname", f"Dangling CNAME {host} -> {cn}", "high", "https://" + host, conf="likely",
                   fix="Remove unused DNS or reclaim target.", tags=["takeover"]); continue
        for svc, sig in TAKEOVER.items():
            if svc in cn:
                r = ctx.cl.request("GET", "https://" + host + "/", follow=True) or ctx.cl.request("GET", "http://" + host + "/", follow=True)
                if r and sig.lower() in r.body.lower():
                    report(ctx, "subdomain-takeover", f"Possible takeover: {host} -> {cn}", "critical",
                           "https://" + host, r=r, ev=sig, fix="Remove CNAME or claim resource.", tags=["takeover"])

def mod_email(ctx, host):
    if is_ip(host): return
    dom = host[4:] if host.startswith("www.") else host
    u = "dns://" + dom
    spf = [t for t in doh(ctx, dom, "TXT") if "v=spf1" in t]
    if not spf:
        report(ctx, "spf-missing", "No SPF record", "low", u, fix='TXT "v=spf1 include:<provider> -all"', tags=["email"])
    elif re.search(r"[+?]all", spf[0]):
        report(ctx, "spf-weak", "SPF allows any sender (+all/?all)", "medium", u, ev=spf[0], fix="Use -all or ~all.", tags=["email"])
    dm = [t for t in doh(ctx, "_dmarc." + dom, "TXT") if "DMARC1" in t]
    if not dm:
        report(ctx, "dmarc-missing", "No DMARC record", "low", u, fix='TXT _dmarc "v=DMARC1; p=quarantine; rua=mailto:..."', tags=["email"])
    elif "p=none" in dm[0].replace(" ", ""):
        report(ctx, "dmarc-none", "DMARC policy p=none", "info", u, ev=dm[0], fix="Move to quarantine/reject.", tags=["email"])

PORTS = {21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 110: "POP3", 143: "IMAP", 445: "SMB", 1433: "MSSQL",
         2375: "Docker API", 3306: "MySQL", 3389: "RDP", 5432: "PostgreSQL", 5601: "Kibana", 5900: "VNC",
         6379: "Redis", 8888: "Jupyter", 9200: "Elasticsearch", 11211: "Memcached", 15672: "RabbitMQ mgmt", 27017: "MongoDB"}
CRIT_P, HIGH_P = {23, 2375, 6379, 9200, 11211, 27017}, {445, 1433, 3306, 3389, 5432, 5900, 8888, 5601, 15672}

def mod_ports(ctx, host):
    res = {}
    def scan(p):
        try:
            s = socket.create_connection((host, p), timeout=1.2); b = ""
            if p in (21, 22, 25, 110, 143):
                try: s.settimeout(2); b = s.recv(160).decode("utf-8", "ignore").strip()
                except Exception: pass
            s.close(); res[p] = b
        except Exception: pass
    with ThreadPoolExecutor(max_workers=30) as ex: list(ex.map(scan, PORTS))
    ctx.banners[host] = res
    for p, b in sorted(res.items()):
        sev = "critical" if p in CRIT_P else "high" if p in HIGH_P else "info"
        report(ctx, f"port-{p}", f"{PORTS[p]} ({p}/tcp) reachable", sev, f"tcp://{host}:{p}", ev=b, tags=["ports"],
               fix="Firewall the service or bind localhost." if sev != "info" else "", conf="confirmed")

CPE = {"nginx": ("f5", "nginx"), "apache": ("apache", "http_server"), "php": ("php", "php"), "wordpress": ("wordpress", "wordpress"),
       "jquery": ("jquery", "jquery"), "openssh": ("openbsd", "openssh"), "openssl": ("openssl", "openssl"), "drupal": ("drupal", "drupal"),
       "bootstrap": ("getbootstrap", "bootstrap"), "iis": ("microsoft", "internet_information_services"), "lighttpd": ("lighttpd", "lighttpd"),
       "tomcat": ("apache", "tomcat"), "proftpd": ("proftpd", "proftpd")}

def detect_tech(main, banners):
    h, b, t = main.headers, main.body, {}
    m = re.search(r"(nginx|apache|lighttpd|microsoft-iis|openresty)/([\d.]+)", h.get("server", ""), re.I)
    if m: t[{"microsoft-iis": "iis", "openresty": "nginx"}.get(m.group(1).lower(), m.group(1).lower())] = (m.group(2), "Server header")
    m = re.search(r"PHP/([\d.]+)", h.get("x-powered-by", ""), re.I)
    if m: t["php"] = (m.group(1), "X-Powered-By")
    m = re.search(r'name=["\']generator["\'][^>]*content=["\']([^"\']+)', b, re.I) or re.search(r'content=["\']([^"\']+)["\'][^>]*name=["\']generator', b, re.I)
    if m:
        g = re.match(r"([A-Za-z ]+?)\s*v?([\d.]+)", m.group(1))
        if g: t[g.group(1).strip().lower()] = (g.group(2), "meta generator")
    m = re.search(r"/wp-includes/[^\"']+\?ver=([\d.]+)", b)
    if m and "wordpress" not in t: t["wordpress"] = (m.group(1), "wp-includes ver")
    m = re.search(r"jquery[-./@]v?(\d+\.\d+\.\d+)", b, re.I)
    if m: t["jquery"] = (m.group(1), "script src")
    m = re.search(r"bootstrap[-./@]v?(\d+\.\d+\.\d+)", b, re.I)
    if m: t["bootstrap"] = (m.group(1), "asset")
    ssh = (banners or {}).get(22, "")
    m = re.search(r"OpenSSH_(\d+\.\d+)(p\d+)?", ssh)
    if m: t["openssh"] = (m.group(1) + (":" + m.group(2) if m.group(2) else ""), "SSH banner")
    return t

def local_rules(ctx, base, t):
    v = lambda n: t.get(n, ("", ""))[0]
    if v("jquery") and vt(v("jquery")) < (3, 5, 0):
        report(ctx, "outdated-jquery", f"jQuery {v('jquery')} has known XSS (CVE-2020-11022/11023)", "medium", base,
               fix="Upgrade to jQuery >= 3.5.0.", conf="likely", tags=["versions"])
    if v("bootstrap") and vt(v("bootstrap")) < (3, 4, 1):
        report(ctx, "outdated-bootstrap", f"Bootstrap {v('bootstrap')} known XSS", "low", base,
               fix="Upgrade Bootstrap.", conf="likely", tags=["versions"])
    if v("php") and vt(v("php")) < (8, 2):
        report(ctx, "eol-php", f"PHP {v('php')} end-of-life", "high", base,
               fix="Upgrade to supported PHP.", conf="likely", tags=["versions"])

CACHE_F = os.path.join(os.path.expanduser("~"), ".nullx", "cve_cache.json")
_cache_lock, _nvd_lock, _nvd_last = threading.Lock(), threading.Lock(), [0.0]

def _cache_load():
    try: return json.load(open(CACHE_F))
    except Exception: return {}

def _cache_save(c):
    try:
        os.makedirs(os.path.dirname(CACHE_F), exist_ok=True); json.dump(c, open(CACHE_F, "w"))
    except Exception: pass

def nvd_lookup(ctx, prod, ver):
    key = f"{prod}:{ver}"
    with _cache_lock:
        c = _cache_load()
        if key in c and time.time() - c[key]["ts"] < 7 * 86400: return c[key]["rows"]
    vendor, p = CPE[prod]
    apikey = os.environ.get("NVD_API_KEY")
    q = urllib.parse.urlencode({"virtualMatchString": f"cpe:2.3:a:{vendor}:{p}:{ver}:*:*:*:*:*:*:*", "resultsPerPage": 100})
    with _nvd_lock:
        gap = (0.7 if apikey else 6.2) - (time.time() - _nvd_last[0])
        if gap > 0: time.sleep(gap)
        r = ctx.cl.request("GET", "https://services.nvd.nist.gov/rest/json/cves/2.0?" + q,
                           headers={"apiKey": apikey} if apikey else {}, ext=True, timeout=30, maxread=5000000)
        _nvd_last[0] = time.time()
    if not r or r.status != 200: return None
    rows = []
    try:
        for v in json.loads(r.body).get("vulnerabilities", []):
            cv, score = v["cve"], 0
            for mk in ("cvssMetricV31", "cvssMetricV30", "cvssMetricV2"):
                if cv.get("metrics", {}).get(mk): score = cv["metrics"][mk][0]["cvssData"]["baseScore"]; break
            d = next((x["value"] for x in cv.get("descriptions", []) if x["lang"] == "en"), "")
            rows.append([("cisaExploitAdd" in cv), score, cv["id"], d[:200]])
    except Exception: return None
    rows.sort(reverse=True)
    with _cache_lock:
        c = _cache_load(); c[key] = {"ts": time.time(), "rows": rows}; _cache_save(c)
    return rows

def mod_cve(ctx, base, tech):
    for prod, (ver, src) in list(tech.items())[:8]:
        if prod not in CPE or not ver: continue
        rows = nvd_lookup(ctx, prod, ver)
        if not rows: continue
        for kev, score, cid, d in rows[:4]:
            sev = "critical" if kev or score >= 9 else "high" if score >= 7 else "medium" if score >= 4 else "low"
            report(ctx, cid, f"{cid} (CVSS {score}){' [KEV]' if kev else ''} — {prod} {ver}", sev, base, desc=d,
                   fix=f"Upgrade {prod}; verify real version (distro backports may patch).",
                   conf="tentative", ev=f"{prod} {ver} via {src}", tags=["cve", prod])

# ═══════════════════════ Crawler ═══════════════════════
STATIC = re.compile(r"\.(png|jpe?g|gif|svg|ico|css|woff2?|ttf|eot|pdf|zip|mp4|mp3|webp)(\?|$)", re.I)

def crawl(ctx, base, main, depth, maxp):
    host = urllib.parse.urlparse(base).hostname
    info = {"pages": [], "forms": [], "scripts": set(), "params": {}}
    q, seen, first = [(main.url, 0)], {main.url}, True
    while q and len(info["pages"]) < maxp:
        u, d = q.pop(0)
        r = main if first else ctx.cl.request("GET", u, follow=True)
        first = False
        if not r or r.status >= 400 or "html" not in r.headers.get("content-type", "text/html"): continue
        info["pages"].append(u)
        for fm in re.finditer(r"<form\b([^>]*)>(.*?)</form>", r.body, re.I | re.S):
            attrs, inner = fm.group(1), fm.group(2)
            act = re.search(r'action=["\']([^"\']*)', attrs, re.I)
            meth = (re.search(r'method=["\']?(\w+)', attrs, re.I) or [0, "get"])[1].upper()
            furl = urllib.parse.urljoin(u, html.unescape(act.group(1))) if act and act.group(1) else u
            names = re.findall(r'<(?:input|textarea|select)[^>]*name=["\']([^"\']+)', inner, re.I)
            info["forms"].append({"url": furl, "method": meth, "inputs": names})
            if meth == "GET" and urllib.parse.urlparse(furl).hostname == host:
                pu = urllib.parse.urlparse(furl)
                for n in names: info["params"].setdefault(pu.scheme + "://" + pu.netloc + pu.path, set()).add(n)
        for ref in re.findall(r'(?:href|src|action)\s*=\s*["\']([^"\'#>\s]+)', r.body, re.I):
            ref = html.unescape(ref)
            if ref.startswith(("javascript:", "mailto:", "tel:", "data:")): continue
            full = urllib.parse.urljoin(u, ref)
            pu = urllib.parse.urlparse(full)
            if pu.hostname != host: continue
            if pu.path.endswith(".js"): info["scripts"].add(full); continue
            if STATIC.search(full): continue
            key = pu.scheme + "://" + pu.netloc + pu.path
            for k in urllib.parse.parse_qs(pu.query): info["params"].setdefault(key, set()).add(k)
            if d < depth and key not in seen and len(seen) < maxp * 3:
                seen.add(key); q.append((full, d + 1))
    return info

# ═══════════════════════ Recon ═══════════════════════
SUBS = ["www", "mail", "ftp", "admin", "api", "dev", "staging", "stage", "test", "beta", "cpanel", "webmail", "smtp",
        "ns1", "ns2", "cdn", "shop", "blog", "app", "portal", "vpn", "git", "gitlab", "jenkins", "grafana", "kibana",
        "panel", "static", "assets", "img", "old", "demo", "support", "help", "status", "docs", "m", "mobile", "auth",
        "sso", "login", "dashboard", "internal", "intranet", "uat", "qa", "prod", "backup", "db", "sql", "jira", "confluence"]

def recon(ctx, domains, scope):
    found = set()
    for d in domains:
        sources = [
            ("crt.sh", f"https://crt.sh/?q=%25.{d}&output=json", "crt"),
        ]
        for src_name, url, parser in sources:
            r = ctx.cl.request("GET", url, ext=True, timeout=45, maxread=12000000)
            if r and r.status == 200:
                try:
                    for blob in re.findall(r'"name_value":"([^"]+)"', r.body):
                        for nm in blob.split("\\n"):
                            nm = nm.strip().lower().lstrip("*.")
                            if nm.endswith(d) and re.match(r"^[a-z0-9.\-]+$", nm): found.add(nm)
                except Exception: pass
        out(f"[recon] crt.sh {d}: {len(found)} names")
        try: wild = socket.gethostbyname("nx-" + "".join(random.choices(string.ascii_lowercase, k=10)) + "." + d)
        except Exception: wild = None
        def res(sub):
            n = f"{sub}.{d}"
            try: ip = socket.gethostbyname(n)
            except Exception: return
            if ip != wild: found.add(n)
        with ThreadPoolExecutor(max_workers=30) as ex: list(ex.map(res, SUBS))
        # permutations
        perms = set()
        for h in list(found)[:20]:
            parts = h.split(".")
            if len(parts) < 3: continue
            base = ".".join(parts[-2:])
            sub = parts[0]
            for suffix in ("-dev", "-test", "-stage", "-api", "-prod", "dev-", "test-", "api-"):
                if suffix.startswith("-"): perms.add(f"{sub}{suffix}.{base}")
                else: perms.add(f"{suffix}{sub}.{base}")
        for p in list(perms)[:50]:
            try:
                if socket.gethostbyname(p) and p.endswith(d): found.add(p)
            except Exception: pass
    hosts = sorted(h for h in found if scope.allows(h))
    out(f"[recon] {len(found)} candidates, {len(hosts)} in scope")
    return hosts

def probe(ctx, host):
    for sch in ("https", "http"):
        r = ctx.cl.request("GET", f"{sch}://{host}/", follow=True, timeout=8)
        if r:
            t = re.search(r"<title[^>]*>([^<]{0,80})", r.body, re.I)
            out(f"[live] {r.status} {sch}://{host} {dim('[' + (t.group(1).strip() if t else '') + '] ' + r.headers.get('server', ''))}")
            return f"{sch}://{host}"
    return None

# ═══════════════════════ Notifications ═══════════════════════
def notify(ctx, spec, text):
    kind, _, rest = spec.partition(":")
    try:
        if kind == "telegram":
            token, _, chat = rest.rpartition(":")
            ctx.cl.request("POST", f"https://api.telegram.org/bot{token}/sendMessage", ext=True,
                           headers={"Content-Type": "application/x-www-form-urlencoded"},
                           body=urllib.parse.urlencode({"chat_id": chat, "text": text[:4000], "disable_web_page_preview": "true"}))
        elif kind in ("discord", "slack"):
            url = rest if rest.startswith("http") else "https:" + rest
            ctx.cl.request("POST", url, ext=True, headers={"Content-Type": "application/json"},
                           body=json.dumps({"content": text[:1900]} if kind == "discord" else {"text": text[:3000]}))
        elif kind == "file":
            open(rest, "a", encoding="utf-8").write(text + "\n")
    except Exception as e:
        out(dim(f"[notify] failed: {e}"))

# ═══════════════════════ Wayback ═══════════════════════
SENSITIVE_EXT = re.compile(r"\.(bak|old|sql|zip|tar\.gz|env|log|conf|config|ini|swp|orig|dump|7z|rar|pem|key|backup|sav)(\?|$)", re.I)

def mod_wayback(ctx, base, info, soft):
    host = urllib.parse.urlparse(base).hostname
    r = ctx.cl.request("GET", f"https://web.archive.org/cdx/search/cdx?url={host}/*&output=text&fl=original&collapse=urlkey&limit=5000",
                       ext=True, timeout=45, maxread=8000000)
    if not r or r.status != 200:
        out(dim("  wayback: unavailable")); return
    urls = [u for u in r.body.split() if urllib.parse.urlparse(u).hostname == host]
    sens, nparams = [], 0
    for u in urls:
        pu = urllib.parse.urlparse(u)
        key = base + pu.path
        for k in urllib.parse.parse_qs(pu.query):
            if len(info["params"].get(key, ())) < 8 and len(info["params"]) < 60:
                info["params"].setdefault(key, set()).add(k); nparams += 1
        if SENSITIVE_EXT.search(u): sens.append(base + pu.path + ("?" + pu.query if pu.query else ""))
    out(dim(f"  wayback: {len(urls)} archived, {nparams} params, {len(sens)} sensitive"))
    report(ctx, "wayback-urls", f"{len(urls)} archived URLs", "info", base,
           extracted=sorted(set(urllib.parse.urlparse(u).path for u in urls))[:100], tags=["recon", "wayback"])
    for u in list(dict.fromkeys(sens))[:40]:
        rr = ctx.cl.request("GET", u)
        if rr and rr.status == 200 and not is_soft(rr, soft) and not re.match(r"(?is)^\s*(<!doctype html|<html)", rr.body):
            report(ctx, "archived-sensitive-live", "Archived sensitive file still live", "high", u, r=rr, conf="likely",
                   ev=rr.body[:150], fix="Remove file; rotate secrets.", tags=["exposure", "wayback"])

# ═══════════════════════ Wordlist ═══════════════════════
def mod_wordlist(ctx, base, path, soft):
    words = [l.strip() for l in open(path, encoding="utf-8", errors="ignore") if l.strip() and not l.startswith("#")][:30000]
    rnd = ctx.cl.request("GET", base + "/" + "".join(random.choices(string.ascii_lowercase, k=14)) + "zz")
    bloc = rnd.headers.get("location") if rnd and rnd.status in (301, 302, 307) else None
    hits = []
    def chk(w):
        r = ctx.cl.request("GET", base + "/" + w.lstrip("/"))
        if not r or r.status not in (200, 204, 301, 302, 307, 401, 403) or is_soft(r, soft): return
        if r.status in (301, 302, 307) and (r.headers.get("location") == bloc or r.headers.get("location", "").rstrip("/").endswith(w.rstrip("/"))): return
        hits.append(f"{r.status} /{w.lstrip('/')} ({r.len}b)")
    with ThreadPoolExecutor(max_workers=ctx.args.threads) as ex: list(ex.map(chk, words))
    out(dim(f"  wordlist: {len(words)} words, {len(hits)} hits"))
    if hits: report(ctx, "content-discovery", f"{len(hits)} paths via wordlist", "info", base,
                    extracted=sorted(hits)[:200], tags=["recon", "discovery"])

# ═══════════════════════ Plugins ═══════════════════════
def load_plugins(path):
    plugs = []
    if path and os.path.isdir(path):
        for fn in sorted(os.listdir(path)):
            if fn.endswith(".py"):
                try:
                    spec = importlib.util.spec_from_file_location("nxp_" + fn[:-3], os.path.join(path, fn))
                    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
                    if hasattr(m, "run"): plugs.append(m)
                except Exception as e: out(f"[!] plugin {fn} failed: {e}", force=True)
    return plugs

# ═══════════════════════ Templates loader ═══════════════════════
def normalize_tpl(t):
    if not isinstance(t, dict) or "id" not in t: return None
    nuclei = "http" in t and "requests" not in t
    info = t.setdefault("info", {})
    tg = info.get("tags", [])
    info["tags"] = [x.strip() for x in tg.split(",") if x.strip()] if isinstance(tg, str) else list(tg)
    sev = str(info.get("severity", "info")).lower()
    info["severity"] = sev if sev in SEVS else "info"
    info.setdefault("name", t["id"]); info.setdefault("remediation", info.get("remediation") or "")
    reqs = t.get("requests") or t.get("http") or []
    clean = []
    for rq in reqs:
        if "raw" in rq or "path" not in rq: return None
        if any(m.get("type") not in ("word", "regex", "status", "size", "dsl") for m in rq.get("matchers", [])): return None
        if nuclei:
            rq.setdefault("matchers-condition", "or")
            rq.setdefault("stop-at-first-match", False)
        rq["redirects"] = bool(rq.get("redirects", False))
        clean.append(rq)
    t["requests"] = clean
    return t if clean else None

def load_templates(path=None):
    tpls, skipped = list(BUILTIN), 0
    if path and os.path.isdir(path):
        for root, _, files in os.walk(path):
            for fn in files:
                fp = os.path.join(root, fn)
                try:
                    raw = None
                    if fn.endswith(".json"): raw = json.load(open(fp, encoding="utf-8"))
                    elif fn.endswith((".yaml", ".yml")) and yaml: raw = yaml.safe_load(open(fp, encoding="utf-8"))
                    if raw is not None:
                        nt = normalize_tpl(raw)
                        if nt: tpls.append(nt)
                        else: skipped += 1
                except Exception as e:
                    out(f"[!] template load failed {fp}: {e}", force=True)
    if skipped: out(dim(f"[templates] {skipped} unsupported templates skipped"))
    return tpls

# ═══════════════════════ Context & report ═══════════════════════
class Ctx: pass

def report(ctx, fid, name, sev, url, desc="", fix="", ev="", conf="confirmed", tags=(), r=None, extracted=None):
    ctx.store.add(id=fid, name=name, severity=sev, confidence=conf, host=urllib.parse.urlparse(url).hostname or url,
                  url=url, description=desc or name, remediation=fix,
                  evidence=redact(ev, ctx.args.no_redact)[:500] if ev else "",
                  curl=r.curl() if r else "", tags=list(tags), extracted=extracted or [], reference=[])

def origin(url):
    p = urllib.parse.urlparse(url)
    return f"{p.scheme}://{p.netloc}"

# ═══════════════════════ Per-host pipeline ═══════════════════════
ALL_CHECKS = {"tls", "headers", "cors", "dns", "ports", "templates", "tech", "cve", "crawl", "js", "params",
              "plugins", "waf", "takeover", "wordpress", "jwt", "ssrf", "crlf", "cloud", "cache", "log4j",
              "default_creds", "favicon"}
QUICK_CHECKS = {"tls", "headers", "templates", "tech", "js", "waf", "takeover", "wordpress", "jwt", "favicon"}

def fetch_main(ctx, url):
    for _ in range(5):
        r = ctx.cl.request("GET", url, follow=False)
        if r and r.status in (301, 302, 303, 307, 308) and r.headers.get("location"):
            nxt = urllib.parse.urljoin(url, r.headers["location"])
            if ctx.cl.scope.allows(urllib.parse.urlparse(nxt).hostname):
                url = nxt; continue
            out(f"[scope] redirect to out-of-scope skipped: {nxt}")
        return r
    return None

def select_templates(ctx):
    a = ctx.args
    inc = set(filter(None, (a.tags or "").split(",")))
    exc = set(filter(None, (a.exclude_tags or "").split(",")))
    sel = []
    for t in ctx.tpls:
        tg = set(t["info"].get("tags", []))
        if (inc and not inc & tg) or (exc & tg): continue
        if a.profile == "quick" and RANK[t["info"]["severity"]] > 1: continue
        sel.append(t)
    return sel

def scan_host(ctx, url):
    a, ck = ctx.args, ctx.checks
    host = urllib.parse.urlparse(url).hostname
    main = fetch_main(ctx, url + "/" if urllib.parse.urlparse(url).path in ("", "/") else url)
    if not main and url.startswith("https://"):
        url = "http://" + url[8:]
        main = fetch_main(ctx, url + "/")
    if not main:
        out(f"[dead] {url}")
        if "takeover" in ck: mod_takeover(ctx, host)
        return
    base = origin(main.url) if ctx.cl.scope.allows(urllib.parse.urlparse(main.url).hostname) else origin(url)
    host = urllib.parse.urlparse(base).hostname
    out(f"\n{dim('━━')} {base} {dim('[' + str(main.status) + '] ' + main.headers.get('server', ''))}")
    step = lambda name, fn, *args: (name in ck) and _safe(fn, *args)

    if base.startswith("https://"): step("tls", mod_tls, ctx, host, urllib.parse.urlparse(base).port or 443)
    step("headers", mod_headers, ctx, base, main)
    step("cors", mod_cors_misc, ctx, base, main)
    if "dns" in ck: _safe(mod_email, ctx, host)
    step("takeover", mod_takeover, ctx, host)
    step("waf", mod_waf, ctx, base, main)
    if "ports" in ck: _safe(mod_ports, ctx, host)
    if "favicon" in ck: _safe(mod_favicon, ctx, base)
    if "jwt" in ck: _safe(mod_jwt, ctx, base, main)

    sr = ctx.cl.request("GET", base + "/" + "".join(random.choices(string.ascii_lowercase, k=16)) + "nx")
    soft = (len(sr.body), sr.body) if sr and sr.status == 200 else None

    if "templates" in ck:
        tpls = select_templates(ctx)
        with ThreadPoolExecutor(max_workers=a.threads) as ex:
            list(ex.map(lambda t: _safe(run_template, ctx, t, base, soft), tpls))

    tech = {}
    if {"tech", "cve"} & ck:
        tech = detect_tech(main, ctx.banners.get(host, {}))
        for k, (v, s) in tech.items(): out(dim(f"  tech: {k} {v} ({s})"))
        _safe(local_rules, ctx, base, tech)
        if "cve" in ck and not a.no_cve: _safe(mod_cve, ctx, base, tech)

    info = {"pages": [], "forms": [], "scripts": set(), "params": {}}
    if {"crawl", "js", "params", "cloud", "ssrf"} & ck:
        info = crawl(ctx, base, main, 0 if a.profile == "quick" else 2, 5 if a.profile == "quick" else 40)
        out(dim(f"  crawl: {len(info['pages'])} pages, {len(info['scripts'])} scripts, "
                f"{sum(len(v) for v in info['params'].values())} params, {len(info['forms'])} forms"))

    step("wordpress", mod_wordpress, ctx, base, main, info)
    if a.wayback: _safe(mod_wayback, ctx, base, info, soft)
    if a.wordlist: _safe(mod_wordlist, ctx, base, a.wordlist, soft)
    if "js" in ck: _safe(mod_js, ctx, base, main, info)
    if "params" in ck: _safe(mod_params, ctx, base, info)
    if "ssrf" in ck: _safe(mod_ssrf, ctx, base, info)
    if "crlf" in ck: _safe(mod_crlf, ctx, base)
    if "cloud" in ck: _safe(mod_cloud_enum, ctx, base, main, info)
    if "cache" in ck: _safe(mod_cache_poison, ctx, base)
    if "log4j" in ck: _safe(mod_log4shell, ctx, base)
    if "default_creds" in ck: _safe(mod_default_creds, ctx, base)

    if "plugins" in ck:
        rep = lambda fid, name, sev, u, **kw: report(ctx, fid, name, sev, u, **kw)
        for p in ctx.plugins: _safe(p.run, base, main, ctx.cl, rep)

def _safe(fn, *args):
    try: return fn(*args)
    except Exception as e:
        out(dim(f"  [warn] {getattr(fn, '__name__', 'check')} failed: {type(e).__name__}: {e}"))

# ═══════════════════════ Reports ═══════════════════════
def score(items):
    s = 100
    for sev, pts, cap in (("critical", 25, 60), ("high", 10, 40), ("medium", 4, 25), ("low", 1, 10)):
        s -= min(sum(1 for f in items if f["severity"] == sev and f["confidence"] != "tentative") * pts, cap)
    s = max(0, s)
    return s, "A" if s >= 90 else "B" if s >= 75 else "C" if s >= 60 else "D" if s >= 40 else "F"

HTML_TPL = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>NullX report</title>
<style>body{background:#0d1117;color:#e6edf3;font:14px system-ui,sans-serif;max-width:980px;margin:auto;padding:16px}
.c{background:#161b22;border-radius:8px;padding:12px;margin:8px 0;border-left:4px solid #888}
.critical{border-color:#ff4d4f}.high{border-color:#ff7a45}.medium{border-color:#faad14}.low{border-color:#40a9ff}.info{border-color:#8c8c8c}
button,input{background:#21262d;color:#e6edf3;border:1px solid #30363d;border-radius:6px;padding:6px 10px;margin:2px}
code{background:#0d1117;padding:6px;border-radius:6px;display:block;overflow:auto;white-space:pre-wrap;word-break:break-all;font-size:12px;margin-top:6px}
.m{color:#8b949e;font-size:12px}.fx{color:#3fb950;margin-top:4px}</style></head><body><h1>NullX Report</h1><div id=meta class=m></div><div id=bar></div>
<input id=q placeholder="search" style="width:60%"><div id=list></div>
<script>const D=__DATA__;const S=["critical","high","medium","low","info"];let on=new Set(S);const $=id=>document.getElementById(id);
$("meta").textContent=D.targets.join(", ")+" | "+D.date+" | "+D.findings.length+" findings | score "+D.score+" ("+D.grade+")";
S.forEach(s=>{const n=D.findings.filter(f=>f.severity==s).length;const b=document.createElement("button");b.textContent=s+" "+n;b.onclick=()=>{on.has(s)?on.delete(s):on.add(s);draw()};$("bar").appendChild(b)});
function el(t,txt,cls){const e=document.createElement(t);if(txt!==undefined)e.textContent=txt;if(cls)e.className=cls;return e}
function draw(){const q=$("q").value.toLowerCase();const L=$("list");L.innerHTML="";
D.findings.filter(f=>on.has(f.severity)&&JSON.stringify(f).toLowerCase().includes(q)).forEach(f=>{
const c=el("div",undefined,"c "+f.severity);c.appendChild(el("b",f.severity.toUpperCase()+" | "+f.name));
c.appendChild(el("div",f.url+"  ["+f.confidence+"]","m"));
if(f.description&&f.description!=f.name)c.appendChild(el("div",f.description));
if(f.remediation)c.appendChild(el("div","Fix: "+f.remediation,"fx"));
if(f.extracted&&f.extracted.length)c.appendChild(el("code",f.extracted.join("\\n")));
if(f.evidence)c.appendChild(el("code",f.evidence));
if(f.curl)c.appendChild(el("code",f.curl));L.appendChild(c)})}
$("q").oninput=draw;draw();</script></body></html>"""

def write_reports(ctx, outdir, started, targets, fmts):
    items = sorted(ctx.store.items, key=lambda f: (RANK[f["severity"]], f["host"] or ""))
    sc, gr = score(items)
    stamp = started.strftime("%Y%m%d_%H%M%S")
    base = os.path.join(outdir, "report_" + stamp)
    data = {"tool": "NullX " + VERSION, "targets": targets, "date": started.isoformat(timespec="seconds"),
            "score": sc, "grade": gr, "stats": ctx.cl.stats, "findings": items}
    paths = []
    if "json" in fmts:
        json.dump(data, open(base + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=2); paths.append(base + ".json")
    if "html" in fmts:
        blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
        open(base + ".html", "w", encoding="utf-8").write(HTML_TPL.replace("__DATA__", blob)); paths.append(base + ".html")
    if "md" in fmts:
        L = [f"# NullX report — {', '.join(targets)}", f"_{data['date']} · score {sc}/100 ({gr})_", ""]
        for f in items:
            if f["severity"] == "info": continue
            L += [f"## [{f['severity'].upper()}] {f['name']}", f"**Asset:** `{f['url']}`  ",
                  f"**Confidence:** {f['confidence']}  ", f"**Tags:** {', '.join(f.get('tags', []))}", "",
                  "### Description", f.get("description", ""), ""]
            if f.get("evidence"): L += ["### Evidence", "```", f["evidence"], "```", ""]
            if f.get("extracted"): L += ["### Extracted", "```", "\n".join(map(str, f["extracted"][:20])), "```", ""]
            if f.get("curl"): L += ["### Steps to reproduce", "```bash", f["curl"], "```", ""]
            if f.get("remediation"): L += ["### Remediation", f["remediation"], ""]
            L.append("---\n")
        open(base + ".md", "w", encoding="utf-8").write("\n".join(L)); paths.append(base + ".md")
    if "csv" in fmts:
        with open(base + ".csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh); w.writerow(["severity", "confidence", "id", "name", "url", "remediation"])
            for f in items: w.writerow([f["severity"], f["confidence"], f["id"], f["name"], f["url"], f.get("remediation", "")])
        paths.append(base + ".csv")
    if "sarif" in fmts:
        lvl = {"critical": "error", "high": "error", "medium": "warning", "low": "note", "info": "note"}
        rules, res = {}, []
        for f in items:
            rules[f["id"]] = {"id": f["id"], "name": f["name"], "shortDescription": {"text": f["name"]},
                              "help": {"text": f.get("remediation") or f["name"]}}
            res.append({"ruleId": f["id"], "level": lvl[f["severity"]],
                        "message": {"text": f["name"] + (" | " + f["evidence"] if f.get("evidence") else "")},
                        "locations": [{"physicalLocation": {"artifactLocation": {"uri": f["url"]}}}]})
        json.dump({"version": "2.1.0", "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
                   "runs": [{"tool": {"driver": {"name": "NullX", "version": VERSION, "rules": list(rules.values())}},
                             "results": res}]},
                  open(base + ".sarif", "w", encoding="utf-8"), indent=1)
        paths.append(base + ".sarif")
    return paths, sc, gr

# ═══════════════════════ CLI ═══════════════════════
def norm(t):
    t = t.strip()
    return t if re.match(r"^https?://", t) else "https://" + t

def main():
    global USE_COLOR, SILENT
    ap = argparse.ArgumentParser(prog="nullx", description="NullX v5 — detection-only recon & vulnerability scanner. Authorized targets only.")
    ap.add_argument("targets", nargs="*"); ap.add_argument("-l", "--list", help="file with targets")
    ap.add_argument("-d", "--domain", action="append", default=[], help="recon root domain (needs --scope)")
    ap.add_argument("--scope", help="scope file: one entry per line (*.x.com, x.com, 10.0.0.0/24, -excluded.x.com)")
    ap.add_argument("--templates", help="dir with extra .json/.yaml templates")
    ap.add_argument("--plugins", help="dir with python plugins")
    ap.add_argument("--profile", choices=["quick", "full"], default="full")
    ap.add_argument("--checks"); ap.add_argument("--skip")
    ap.add_argument("--rate", type=float, default=8, help="max requests/sec per host")
    ap.add_argument("--threads", type=int, default=20); ap.add_argument("--hosts", type=int, default=4)
    ap.add_argument("--timeout", type=float, default=10)
    ap.add_argument("-H", "--header", action="append", default=[], help="extra header (e.g. 'Cookie: a=b')")
    ap.add_argument("--proxy"); ap.add_argument("--ua", default=UA)
    ap.add_argument("--out", default="nullx_out"); ap.add_argument("--format", default="json,html,md")
    ap.add_argument("--min-severity", default="info", choices=SEVS)
    ap.add_argument("--tags"); ap.add_argument("--exclude-tags")
    ap.add_argument("--no-redact", action="store_true"); ap.add_argument("--no-cve", action="store_true")
    ap.add_argument("--no-color", action="store_true"); ap.add_argument("--silent", action="store_true")
    ap.add_argument("--list-templates", action="store_true"); ap.add_argument("--fail-on", choices=SEVS)
    ap.add_argument("--version", action="version", version="NullX " + VERSION)
    ap.add_argument("--monitor", type=int, metavar="SEC", help="run continuously every SEC seconds")
    ap.add_argument("--notify", action="append", default=[], help="telegram:TOKEN:CHATID | discord:WEBHOOK | slack:WEBHOOK | file:PATH")
    ap.add_argument("--notify-min", default="high", choices=SEVS)
    ap.add_argument("--wayback", action="store_true", help="mine web.archive.org URLs/params")
    ap.add_argument("--wordlist", help="path wordlist for content discovery")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--wp", action="store_true", help="WordPress-focused scan")
    ap.add_argument("--wpscan-token", help="WPScan API token (or env WPSCAN_API_TOKEN)")
    ap.add_argument("--wf-feed", help="Wordfence Intelligence JSON feed file")
    ap.add_argument("--wp-db", help="your own WP vuln DB (json)")
    ap.add_argument("--wp-plugins-file", help="extra plugin slugs to probe")
    ap.add_argument("--wp-no-active", action="store_true", help="passive plugin detection only")
    a = ap.parse_args()
    USE_COLOR, SILENT = not a.no_color and sys.stdout.isatty(), a.silent
    if a.list_templates:
        for t in load_templates(a.templates):
            print(f"{t['info']['severity']:9} {t['id']:32} {','.join(t['info'].get('tags', []))}")
        return
    targets = [norm(t) for t in a.targets]
    if a.list: targets += [norm(l) for l in open(a.list, encoding="utf-8") if l.strip() and not l.startswith("#")]
    if not targets and not a.domain and not sys.stdin.isatty():
        targets += [norm(l) for l in sys.stdin if l.strip()]
    if not targets and not a.domain: ap.error("no targets")
    if a.scope: scope = Scope.from_file(a.scope)
    elif len(targets) == 1 and not a.domain: scope = Scope([urllib.parse.urlparse(targets[0]).hostname])
    else: sys.exit("Multiple targets / recon require --scope <file>. Refusing to run without it.")
    hdrs = dict(h.split(":", 1) for h in a.header if ":" in h)
    hdrs = {k.strip(): v.strip() for k, v in hdrs.items()}
    ctx = Ctx()
    ctx.args, ctx.banners = a, {}
    ctx.cl = Client(scope, Limiter(a.rate), hdrs, a.proxy, a.timeout, a.ua)
    ctx.store = Store(a.out, a.min_severity)
    ctx.tpls, ctx.plugins = load_templates(a.templates), load_plugins(a.plugins)
    ctx.wpdb = build_wpdb(a)
    if a.wp and not a.tags: a.tags = "wordpress,exposure"
    ck = set(a.checks.split(",")) if a.checks else (QUICK_CHECKS if a.profile == "quick" else ALL_CHECKS)
    if a.wp and not a.checks: ck = {"wordpress", "templates", "tls", "headers", "cve", "tech", "waf", "takeover", "js", "favicon", "jwt"}
    ctx.checks = ck - set(filter(None, (a.skip or "").split(",")))
    out(f"NullX {VERSION} | profile={a.profile} | rate={a.rate}/s/host | templates={len(ctx.tpls)} | plugins={len(ctx.plugins)}")
    out(dim("Scope enforced on every request. Test only what you own or are authorized to test."))
    os.makedirs(a.out, exist_ok=True)
    state_f, done_f = os.path.join(a.out, "state.json"), os.path.join(a.out, "done.txt")
    def load_state():
        try: return json.load(open(state_f))
        except Exception: return {"keys": [], "hosts": []}
    def run_cycle():
        started = datetime.now()
        ctx.store = Store(a.out, a.min_severity)
        tg, st = list(targets), load_state()
        known = set(st["hosts"])
        if a.domain:
            hosts = recon(ctx, a.domain, scope)
            for h in hosts:
                u = probe(ctx, h); tg.append(u or "https://" + h)
                if known and h not in known:
                    ctx.store.add(id="new-asset", name=f"New in-scope asset: {h}", severity="info", confidence="confirmed",
                                  host=h, url="https://" + h, description="Host not seen before",
                                  remediation="", evidence="", curl="", tags=["recon", "monitor"], extracted=[], reference=[])
            st["hosts"] = sorted(known | set(hosts))
        live = []
        for t in dict.fromkeys(tg):
            if not scope.allows(urllib.parse.urlparse(t).hostname): out(f"[scope] skipped: {t}")
            else: live.append(t)
        if a.resume and os.path.exists(done_f):
            done = set(open(done_f).read().split()); live = [t for t in live if t not in done]
        if not live: out("No in-scope targets."); return live
        def work(t):
            _safe(scan_host, ctx, t)
            open(done_f, "a").write(t + "\n")
        with ThreadPoolExecutor(max_workers=a.hosts) as ex: list(ex.map(work, live))
        paths, sc, gr = write_reports(ctx, a.out, started, live, set(a.format.split(",")))
        cnt = {x: sum(1 for f in ctx.store.items if f["severity"] == x) for x in SEVS}
        out("\n" + " | ".join(col(x, f"{x} {n}") for x, n in cnt.items()), force=True)
        out(f"score {sc}/100 ({gr}) | requests {ctx.cl.stats['requests']} | blocked-by-scope {ctx.cl.stats['blocked']} "
            f"| errors {ctx.cl.stats['errors']} | {int((datetime.now() - started).total_seconds())}s", force=True)
        for p in paths: out("report: " + p, force=True)
        keys = {f"{f['host']}|{f['id']}|{f['url']}" for f in ctx.store.items}
        if a.notify:
            if not st["keys"]:
                msg = f"NullX baseline: {len(keys)} findings ({cnt['critical']} critical, {cnt['high']} high) on {len(live)} targets"
            else:
                new = [f for f in ctx.store.items if f"{f['host']}|{f['id']}|{f['url']}" not in st["keys"] and RANK[f["severity"]] <= RANK[a.notify_min] or f["id"] == "new-asset"]
                msg = None if not new else f"NullX: {len(new)} NEW finding(s)\n" + "\n".join(f"[{f['severity']}] {f['id']} {f['url']}" for f in new[:15])
            if msg:
                for n in a.notify: notify(ctx, n, msg)
        st["keys"] = sorted(keys); json.dump(st, open(state_f, "w"))
        return live
    try:
        while True:
            run_cycle()
            if not a.monitor: break
            out(dim(f"[monitor] next run in {a.monitor}s (Ctrl+C to stop)"))
            time.sleep(a.monitor)
    except KeyboardInterrupt:
        out("\nstopped.")
    if a.fail_on and any(RANK[f["severity"]] <= RANK[a.fail_on] for f in ctx.store.items): sys.exit(2)

if __name__ == "__main__":
    main()