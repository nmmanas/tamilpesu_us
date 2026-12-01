#!/usr/bin/env python3
"""One-shot Cloudflare Tunnel setup for tamilpesu, without a 10-minute race.

`cloudflared tunnel login` waits only ~10 minutes for the browser Authorize,
which a phone round trip through wa-claude keeps missing. This script keeps a
fresh login running and serves http://100.65.110.19:8796/ (tailnet only),
which redirects to the login URL that is live right now. Once cloudflared has
written ~/.cloudflared/cert.pem it creates the tunnel, routes the DNS name,
writes /etc/cloudflared/config.yml, installs the cloudflared service and exits.
The script never reads the cert or the tunnel credentials.

Run: systemd-run --unit=tamilpesu-tunnel-setup --property=RuntimeMaxSec=1d \
       /usr/bin/python3 /root/tamilpesu/deploy/tunnel-setup.py
"""
import http.server
import json
import os
import re
import subprocess
import threading
import time

TUNNEL = "tamilpesu"
HOSTNAME = "tamilpesu-in.nmmanas.com"
ORIGIN = "http://127.0.0.1:8795"
CERT = "/root/.cloudflared/cert.pem"
BIND = ("100.65.110.19", 8796)

state = {"url": None, "note": "starting"}


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        url = state["url"]
        if url and state["note"] == "waiting":
            self.send_response(302)
            self.send_header("Location", url)
            self.end_headers()
            return
        body = f"tamilpesu tunnel setup: {state['note']}\n".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


def login_loop():
    while not os.path.exists(CERT):
        p = subprocess.Popen(["cloudflared", "tunnel", "login"],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in p.stdout:
            m = re.search(r"https://dash\.cloudflare\.com/argotunnel\S+", line)
            if m:
                state["url"], state["note"] = m.group(0), "waiting"
                print("login url refreshed", flush=True)
        p.wait()
        state["note"] = "refreshing login link"
        time.sleep(2)


def run(*cmd):
    print("+", " ".join(cmd), flush=True)
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout


def setup():
    state["note"] = "authorised; creating tunnel"
    existing = json.loads(run("cloudflared", "tunnel", "list", "--name", TUNNEL, "--output", "json") or "[]")
    if not existing:
        run("cloudflared", "tunnel", "create", TUNNEL)
        existing = json.loads(run("cloudflared", "tunnel", "list", "--name", TUNNEL, "--output", "json"))
    tid = existing[0]["id"]
    run("cloudflared", "tunnel", "route", "dns", "--overwrite-dns", TUNNEL, HOSTNAME)
    os.makedirs("/etc/cloudflared", exist_ok=True)
    with open("/etc/cloudflared/config.yml", "w") as f:
        f.write(f"""# tamilpesu: written by /root/tamilpesu/deploy/tunnel-setup.py
tunnel: {tid}
credentials-file: /root/.cloudflared/{tid}.json
ingress:
  - hostname: {HOSTNAME}
    service: {ORIGIN}
  - service: http_status:404
""")
    if subprocess.run(["systemctl", "cat", "cloudflared"], capture_output=True).returncode != 0:
        run("cloudflared", "service", "install")
    run("systemctl", "restart", "cloudflared")
    state["note"] = f"done: https://{HOSTNAME}/ (tunnel {tid})"
    print(state["note"], flush=True)


if __name__ == "__main__":
    srv = http.server.ThreadingHTTPServer(BIND, Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        login_loop()
        setup()
    except Exception as e:  # keep the page up long enough to show the failure
        state["note"] = f"FAILED: {e}"
        print(state["note"], flush=True)
        time.sleep(600)
        raise
    time.sleep(300)  # leave the "done" page up for a few minutes
