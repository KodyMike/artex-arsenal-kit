# Redirector playbook

## Direct mode (redirector reachable from ARTEX)

1. On the redirector host:
   ```bash
   cp redirector/config.example.json redirector-config.json
   # edit scope_domains/scope_cidrs/allowed_commands; keep token in env
   export REDIRECTOR_TOKEN="$(openssl rand -hex 32)"
   python3 redirector/agent.py --config redirector-config.json
   ```
2. Verify: `curl -H "Authorization: Bearer $REDIRECTOR_TOKEN" http://redirector:8790/status`.
3. In ARTEX: **System → MCP → Add**, name `redirector`, transport `http`, URL `http://redirector:8790/mcp`, env `{"Authorization":"Bearer <token>"}` (masked/encrypted at rest), enable and bind to the agent. The kit preset `redirector` is a template.
4. Optional: HTTPS via `tls_cert`/`tls_key` or a TLS reverse proxy.

## Reverse mode (redirector has no inbound port)

1. Next to ARTEX, run relay:
   ```bash
   export REDIRECTOR_TOKEN="$(openssl rand -hex 32)"        # ARTEX → relay
   export REDIRECTOR_AGENT_TOKEN="$(openssl rand -hex 32)"  # redirector → relay
   python3 redirector/relay.py --config relay-config.json
   ```
2. On redirector:
   ```bash
   export REDIRECTOR_AGENT_TOKEN="..."
   python3 redirector/agent.py --config reverse-config.json   # mode=reverse, relay_url=...
   ```
3. In ARTEX: MCP `http` URL `http://relay:8791/mcp`, headers `Authorization: Bearer <api-token>` and `X-Redirector-Target: redirector-1` (preset `redirector-relay`).
4. Confirm registration: `curl -H "Authorization: Bearer $REDIRECTOR_TOKEN" http://relay:8791/status` lists the agent.

## Token-saving patterns

- Web: `redirector_http` with `include_headers=true`, `max_bytes=16384`, `include_regex` for interesting fields; avoid full HTML dumps.
- Ports: `redirector_tcp` per port or `redirector_exec` nmap `-oG -` with `include_regex`.
- Content: `redirector_exec` ffuf `-s` + `head_lines`/`exclude_regex`; nuclei `-jsonl` + `include_regex`.
- Evidence: keep a compact JSON result in the task, then quote exact evidence in findings via ARTEX tools.

## Troubleshooting

- `401 unauthorized`: token mismatch between agent/relay/ARTEX header.
- `503 no redirector agent registered`: reverse agent is not polling the relay (network/TLS/token) or wrong `agent_name`.
- `504 timed out`: agent unreachable or command exceeded `timeout_s + 15s`; check relay `/status`.
- `403 outside scope`: add the exact domain/CIDR to redirector config (with authorization) or use an in-scope target.
- `command not found`: install the tool on the redirector host or add it to the image.

## Pre-engagement checklist

- [ ] Written authorization covers the redirector host and every in-scope domain/CIDR.
- [ ] `scope_domains` / `scope_cidrs` match the authorization exactly; `allow_private=false` unless private ranges are explicitly in scope.
- [ ] `allowed_commands` is an allowlist of only the binaries the engagement needs (avoid `*`).
- [ ] Shell strings are left off (argv-only); enable `allow_shell` only for a task that genuinely needs it.
- [ ] Bearer token generated with `openssl rand -hex 32`, kept in env/secret storage, never committed.
- [ ] Transport is TLS (`tls_cert`/`tls_key` or a reverse proxy/VPN); the agent/relay is never exposed unauthenticated.
- [ ] `audit_log` path is set and writable so every action is recorded.

## Deployment hardening

- Bind the agent to loopback or an internal interface and front it with a TLS reverse proxy where possible.
- Keep the redirector host patched and minimal; it sees target traffic and your tooling.
- Scope is enforced on every exec/http/tcp/dns call and on HTTP redirects. Set `scope_domains`/`scope_cidrs` explicitly and do not rely on the private-IP guard alone — alternate encodings of an address (IPv4-mapped IPv6 such as `::ffff:127.0.0.1`, 6to4) and the unspecified address (`0.0.0.0`/`::`) are the classic ways a naive scope check gets bypassed.
- Prefer the structured tools (`redirector_http`, `redirector_tcp`, `redirector_dns`) and `argv` over shell strings so scope and the allowlist apply cleanly.

## Cleanup / teardown ledger

- [ ] Stop the agent and relay processes.
- [ ] Remove temporary configs, resource scripts, payloads and wordlists copied to the redirector host.
- [ ] Export the audit JSONL as the engagement action ledger and attach it to the report.
- [ ] Rotate or revoke the Bearer and agent tokens.
- [ ] Confirm no listener or reverse poll is still running (`ps`, `ss -ltnp`).
