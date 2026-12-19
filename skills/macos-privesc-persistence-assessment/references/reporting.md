# Reporting — macOS privesc & persistence findings

Write one finding per present indicator. Absent/hardened checks are noted briefly as "assessed, no issue" so coverage is visible. Impact is **described, never demonstrated** — demonstrating it is a G1 step (`hitl.md`).

## Finding format

- **Title** — the weakness and its effect, e.g. "World-writable root LaunchDaemon → local root".
- **Surface** — privesc or persistence, and which indicator from the reference files.
- **State** — present / absent / inconclusive (say why if inconclusive — e.g. a G2 check you did not run).
- **Evidence** — the exact read-only command and its relevant output (redact secrets/paths to what the report needs).
- **Impact** — what a local attacker with the stated starting access *could* do; described, not performed.
- **Severity** — Critical / High / Medium / Low / Info, rated against the engagement's assumed starting position.
- **Remediation** — the concrete fix, and who applies it (user vs MDM admin).
- **Remediation limitations & risks** — required. What the fix might break, what it does *not* cover, its operational cost, and any residual risk. A remediation without its limitations is not finished.
- **PoC follow-up (optional)** — whether a scoped, G1-approved proof-of-concept would add value; never run here.

## Every recommendation carries its limitations

The user asked for this explicitly: each recommendation states both what it buys and what it costs or misses. Examples:

- "Remove `NOPASSWD` from sudoers." → *Limitation:* may break automation/scripts that relied on passwordless sudo; confirm with the owner and stage the change.
- "Remove the unknown LaunchDaemon." → *Limitation:* if it is legitimate-but-undocumented, removal breaks that function; verify ownership before acting, and this is a G1 change, not part of the assessment.
- "Update macOS to the patched release." → *Limitation:* requires a maintenance window and may affect app/kext compatibility; it closes the known-CVE gap but not configuration weaknesses.
- "Revoke an app's Full Disk Access." → *Limitation:* the app may lose needed functionality; re-grant narrowly via a PPPC profile rather than ad hoc.

## Severity model

- **Critical** — a present, unconditional local-root path (world-writable root LaunchDaemon/target, writable sudoers include, passwordless-sudo admin).
- **High** — a strong, likely-usable escalation or stealthy high-privilege persistence (dylib hijack into a root process, unknown unsigned daemon/kext/auth plugin, `DYLD_INSERT_LIBRARIES` set system-wide).
- **Medium** — a weakness needing another condition (writable dir in a privileged PATH, extra Secure-Token admin, legacy login hook present).
- **Low** — hygiene gaps with limited direct impact (a benign extra login item, verbose init file).
- **Info** — inventory and assessed-clean controls, plus OS/patch context.

## HITL decision log

Record every gated decision so the engagement has an audit trail and nobody is asked twice:

- **Decision** — what was asked (the Issue line).
- **Gate** — G1 / G2 / G3.
- **Recommendation given** — and its stated limitations.
- **Outcome** — approved / declined / deferred, by whom, when.
- **Action taken** — exactly what was (or was not) done as a result.

Default outcomes (no answer received) are the conservative ones: do not act, do not include. Note those too.
