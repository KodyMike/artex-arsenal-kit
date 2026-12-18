import json
import os
import pathlib
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "redirector"))
import agent as redirector_agent
import relay as redirector_relay
import core as redirector_core


def call(url, token=None, method="GET", payload=None, headers=None, timeout=15):
    hdrs = {"Accept": "application/json"}
    if token:
        hdrs["Authorization"] = "Bearer " + token
    if headers:
        hdrs.update(headers)
    data = None
    if payload is not None:
        data = json.dumps(payload).encode()
        hdrs["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", "replace")
            return resp.status, (json.loads(raw) if raw.strip() else {})
    except urllib.error.HTTPError as ex:
        raw = ex.read().decode("utf-8", "replace")
        try:
            body = json.loads(raw) if raw.strip() else {}
        except Exception:
            body = {"raw": raw}
        return ex.code, body


class RedirectorDirectTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.audit = pathlib.Path(self.tmp.name) / "audit.jsonl"
        self.cfg = {
            "listen_host": "127.0.0.1", "listen_port": 0, "token": "tok-direct",
            "agent_name": "direct-1", "audit_log": str(self.audit),
            "allow_private": False, "scope_domains": ["example.com"],
            "scope_cidrs": ["127.0.0.1/32"], "allowed_commands": [],
            "allow_shell": True, "default_timeout_s": 10, "max_output_bytes": 65536,
            "verify_tls": True, "use_env_proxy": False,
        }
        self.srv = redirector_agent.make_server(self.cfg)
        self.thread = threading.Thread(target=self.srv.serve_forever, daemon=True)
        self.thread.start()
        self.base = "http://127.0.0.1:%d" % self.srv.server_address[1]

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        self.tmp.cleanup()

    def test_auth_and_status(self):
        code, _ = call(self.base + "/status")
        self.assertEqual(code, 401)
        code, body = call(self.base + "/status", token="tok-direct")
        self.assertEqual(code, 200)
        self.assertEqual(body["agent"], "direct-1")

    def test_exec_filtering_and_scope(self):
        code, body = call(self.base + "/v1/exec", token="tok-direct", method="POST",
                          payload={"command": "printf 'alpha\\nbeta\\ngamma\\n'", "include_regex": "beta|gamma"})
        self.assertEqual(code, 200, body)
        self.assertIn("beta", body["stdout"])
        self.assertNotIn("alpha", body["stdout"])
        code, body = call(self.base + "/v1/http", token="tok-direct", method="POST",
                          payload={"url": "http://127.0.0.2/"})
        self.assertEqual(code, 403, body)
        code, body = call(self.base + "/v1/http", token="tok-direct", method="POST",
                          payload={"url": self.base + "/health"})
        self.assertEqual(code, 200, body)
        self.assertEqual(body["status"], 200)
        lines = [json.loads(x) for x in self.audit.read_text(encoding="utf-8").splitlines()]
        self.assertTrue(any(e["action"] == "exec" for e in lines))
        self.assertTrue(any(e["action"] == "http" for e in lines))

    def test_mcp_endpoint(self):
        code, body = call(self.base + "/mcp", token="tok-direct", method="POST",
                          payload={"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25"}})
        self.assertEqual(code, 200, body)
        self.assertEqual(body["result"]["serverInfo"]["name"], "artex-redirector")
        code, body = call(self.base + "/mcp", token="tok-direct", method="POST",
                          payload={"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        names = [t["name"] for t in body["result"]["tools"]]
        self.assertIn("redirector_exec", names)
        self.assertIn("redirector_http", names)
        code, body = call(self.base + "/mcp", token="tok-direct", method="POST",
                          payload={"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                                   "params": {"name": "redirector_exec", "arguments": {"command": "echo mcp-ok"}}})
        text = body["result"]["content"][0]["text"]
        self.assertIn("mcp-ok", text)
        self.assertFalse(body["result"]["isError"])

    def test_stdio_mcp_bridge(self):
        msgs = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25"}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "redirector_exec", "arguments": {"command": "echo bridge-ok"}}},
        ]
        proc = subprocess.run([sys.executable, str(ROOT / "redirector" / "mcp_bridge.py"), "--url", self.base, "--token", "tok-direct"],
                              input="\n".join(json.dumps(m) for m in msgs) + "\n",
                              capture_output=True, text=True, timeout=20)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        responses = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
        self.assertEqual(len(responses), 3)
        self.assertEqual(responses[0]["result"]["serverInfo"]["name"], "artex-redirector")
        self.assertIn("redirector_tcp", [t["name"] for t in responses[1]["result"]["tools"]])
        self.assertIn("bridge-ok", responses[2]["result"]["content"][0]["text"])


class RedirectorReverseTunnelTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.relay_cfg = {
            "listen_host": "127.0.0.1", "listen_port": 0,
            "token": "api-tok", "agent_token": "agent-tok",
            "audit_log": str(pathlib.Path(self.tmp.name) / "relay-audit.jsonl"),
            "default_timeout_s": 10,
        }
        self.srv = redirector_relay.make_server(self.relay_cfg)
        self.thread = threading.Thread(target=self.srv.serve_forever, daemon=True)
        self.thread.start()
        self.base = "http://127.0.0.1:%d" % self.srv.server_address[1]
        cfg = {
            "mode": "reverse", "relay_url": self.base, "agent_name": "r1",
            "token": "agent-tok", "audit_log": str(pathlib.Path(self.tmp.name) / "agent-audit.jsonl"),
            "allow_private": False, "scope_domains": ["example.com"], "scope_cidrs": [],
            "allowed_commands": [], "allow_shell": True, "default_timeout_s": 10,
        }
        self.cfg_path = pathlib.Path(self.tmp.name) / "reverse.json"
        self.cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
        self.proc = subprocess.Popen([sys.executable, str(ROOT / "redirector" / "agent.py"), "--config", str(self.cfg_path)],
                                     stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        deadline = time.time() + 10
        registered = False
        while time.time() < deadline:
            code, body = call(self.base + "/status", token="api-tok")
            if code == 200 and "r1" in body.get("agents", []):
                registered = True
                break
            time.sleep(0.2)
        self.assertTrue(registered, "reverse agent did not register")

    def tearDown(self):
        try:
            self.proc.terminate()
            self.proc.wait(timeout=5)
        except Exception:
            self.proc.kill()
        self.srv.shutdown()
        self.srv.server_close()
        self.tmp.cleanup()

    def test_reverse_exec_and_mcp(self):
        code, body = call(self.base + "/v1/exec", token="api-tok", method="POST",
                          payload={"command": "echo tunnel-ok"},
                          headers={"X-Redirector-Target": "r1"})
        self.assertEqual(code, 200, body)
        self.assertIn("tunnel-ok", body["stdout"])
        code, body = call(self.base + "/mcp", token="api-tok", method="POST",
                          payload={"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                   "params": {"name": "redirector_status", "arguments": {}}},
                          headers={"X-Redirector-Target": "r1"})
        self.assertEqual(code, 200, body)
        inner = json.loads(body["result"]["content"][0]["text"])
        self.assertEqual(inner["agent"], "r1")


class RedirectorScopeDenialTests(unittest.TestCase):
    """Prove the scope and shell guards actually deny. These exercise core
    directly (no server) so a regression that silently *allows* a blocked
    target fails loudly here."""

    def _cfg(self, **over):
        cfg = {"allow_private": False, "scope_domains": [], "scope_cidrs": [],
               "allowed_commands": [], "allow_shell": False}
        cfg.update(over)
        return cfg

    def test_out_of_scope_domain_denied(self):
        cfg = self._cfg(scope_domains=["example.com"])
        self.assertTrue(redirector_core.check_host_scope("example.com", cfg))
        self.assertTrue(redirector_core.check_host_scope("app.example.com", cfg))
        for bad in ("evil.com", "notexample.com", "example.com.evil.com"):
            with self.assertRaises(redirector_core.ScopeError, msg=bad):
                redirector_core.check_host_scope(bad, cfg)

    def test_private_ip_denied_without_allow_private(self):
        cfg = self._cfg()
        for bad in ("127.0.0.1", "10.0.0.5", "192.168.1.1", "169.254.1.1", "::1"):
            with self.assertRaises(redirector_core.ScopeError, msg=bad):
                redirector_core.check_host_scope(bad, cfg)
        # explicit opt-in allows a private host
        self.assertTrue(redirector_core.check_host_scope("10.0.0.5", self._cfg(allow_private=True)))

    def test_ipv4_mapped_ipv6_cannot_bypass_private_guard(self):
        cfg = self._cfg()
        for bad in ("::ffff:127.0.0.1", "::ffff:10.0.0.5", "::ffff:169.254.0.1"):
            with self.assertRaises(redirector_core.ScopeError, msg=bad):
                redirector_core.check_host_scope(bad, cfg)

    def test_unspecified_address_always_denied(self):
        for bad in ("0.0.0.0", "::", "::ffff:0.0.0.0"):
            with self.assertRaises(redirector_core.ScopeError, msg=bad):
                redirector_core.check_host_scope(bad, self._cfg(allow_private=True))
            with self.assertRaises(redirector_core.ScopeError, msg=bad):
                redirector_core.check_host_scope(bad, self._cfg(scope_cidrs=["0.0.0.0/0"]))

    def test_out_of_scope_ip_denied_and_cidr_enforced(self):
        cfg = self._cfg(scope_cidrs=["203.0.113.0/24"])
        self.assertTrue(redirector_core.check_host_scope("203.0.113.200", cfg))
        for bad in ("203.0.114.1", "198.51.100.7", "8.8.8.8"):
            with self.assertRaises(redirector_core.ScopeError, msg=bad):
                redirector_core.check_host_scope(bad, cfg)
        # a CIDR may explicitly bring an otherwise-private host into scope
        self.assertTrue(redirector_core.check_host_scope("10.1.2.3", self._cfg(scope_cidrs=["10.1.2.0/24"])))

    def test_url_scope_rejects_non_http_and_out_of_scope(self):
        cfg = self._cfg(scope_domains=["example.com"])
        with self.assertRaises(redirector_core.ScopeError):
            redirector_core.check_url_scope("file:///etc/passwd", cfg)
        with self.assertRaises(redirector_core.ScopeError):
            redirector_core.check_url_scope("http://evil.com/x", cfg)
        self.assertTrue(redirector_core.check_url_scope("https://example.com/x", cfg))

    def test_shell_disabled_by_default(self):
        cfg = self._cfg()
        code, body = redirector_core.do_exec({"command": "echo hi"}, cfg)
        self.assertEqual(code, 403, body)
        self.assertFalse(body["ok"])
        self.assertIn("allow_shell", body["error"])
        # argv always works, even with shell disabled
        code, body = redirector_core.do_exec({"argv": ["echo", "argv-ok"]}, cfg)
        self.assertEqual(code, 200, body)
        self.assertIn("argv-ok", body["stdout"])
        # shell strings run only when explicitly opted in
        code, body = redirector_core.do_exec({"command": "echo shell-ok"}, self._cfg(allow_shell=True))
        self.assertEqual(code, 200, body)
        self.assertIn("shell-ok", body["stdout"])

    def test_allowed_commands_enforced(self):
        cfg = self._cfg(allowed_commands=["echo"])
        code, body = redirector_core.do_exec({"argv": ["echo", "ok"]}, cfg)
        self.assertEqual(code, 200, body)
        code, body = redirector_core.do_exec({"argv": ["cat", "/etc/hosts"]}, cfg)
        self.assertEqual(code, 403, body)
        self.assertIn("allowed_commands", body["error"])

    def test_exec_denies_out_of_scope_target_in_command(self):
        cfg = self._cfg(scope_domains=["example.com"], allow_shell=True)
        code, body = redirector_core.do_exec({"command": "curl http://evil.com/"}, cfg)
        self.assertEqual(code, 403, body)
        self.assertIn("evil.com", body["error"])


if __name__ == "__main__":
    unittest.main()
