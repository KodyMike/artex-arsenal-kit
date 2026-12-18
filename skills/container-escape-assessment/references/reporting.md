# Reporting

Turn each present indicator into a finding the client can act on. Findings are
the deliverable of this skill — not shells.

## Finding format

- **Title** — short, e.g. "Docker socket mounted read-write into container".
- **Severity** — see model below.
- **Evidence** — the exact read-only command run and its relevant output
  (redact secrets). Enough to reproduce the *detection*, not an exploit.
- **Impact** — what an attacker could achieve, described. State the realistic
  outcome (e.g. "host-root-equivalent control") without performing it.
- **Affected** — container/image/pod identifier and the host if known.
- **Remediation** — the concrete config change from `escape-surface.md`.
- **Follow-up** — if a proof-of-concept would add value, note it here as an
  action requiring separate rules-of-engagement approval. Do not execute it.

## Severity model

- **Critical** — present indicator gives a direct, well-understood path to
  host-root-equivalent control (exposed writable docker.sock; privileged + host
  mounts; writable host root).
- **High** — strong contributor that typically needs one more condition
  (`SYS_ADMIN`, writable cgroup v1, vulnerable runc/kernel by version).
- **Medium** — meaningful weakening of isolation (shared host namespace,
  read-only sensitive mount, non-essential capability).
- **Low / Informational** — hardening gaps and context (missing user namespace,
  readable but low-value env).

Rate on what is *observed*, and say plainly when a Critical rating depends on a
breakout you did not perform — e.g. "socket is writable; host takeover is the
expected result of exploitation, not demonstrated here."

## Tone

Factual and verifiable. Prefer "this configuration permits X" over "we owned the
host". The assessment's credibility is in accurate detection and clear
remediation, not in claimed impact.
