---
name: macos-defense-telemetry-posture
description: "Invoke this skill when an authorized engagement needs a read-only review of a macOS endpoint's defensive and telemetry posture: enumerate which protections and logging are present and whether they would record activity — MDM, EDR/AV agents, Endpoint Security consumers, XProtect/MRT, unified logging and OpenBSM audit, firewall logging, and Gatekeeper/notarization — then report coverage gaps with remediation. Defensive-coverage assessment only; no tampering with or evading these controls."
---

# macOS defense & telemetry posture

Authorized engagements only, against endpoints inside the written scope and approval. Scoped to **the endpoint you were engaged to assess** — never ARTEX's own runtime or sandbox.

**Defensive-coverage assessment, framed for the blue team.** The job is to report *what protection and logging exist on the host and whether they would capture activity* — so the owner can close visibility gaps. This is not an evasion skill: you do not disable, tamper with, blind, or test-evade any control. Finding a gap is a finding to **report and remediate**, never to exploit.

## Human-in-the-loop

This skill is almost entirely autonomous — every check is read-only and low-sensitivity, so it should rarely prompt anyone (that is itself the anti-fatigue design):

- **Autonomous:** all detection and drafting.
- **G2 (ask first):** a check that needs elevation you were not granted, or that could restart a security agent — skip or mark inconclusive instead.
- **G3 (one consolidated ask):** sharing coverage-gap findings with the owner/blue team, since defenders will want to act on them. Use the decision block (Issue → Evidence → Recommendation → Limitations & risks → Options) once, batched — not per control.

## References

- `references/coverage.md` — the catalog of defensive/telemetry controls: read-only detection, why it matters for visibility, how to improve coverage.
- `references/reporting.md` — coverage-gap finding format (each recommendation states its limitations) and severity model.

## Workflow

1. **Confirm scope/platform** and whether the host is managed (sets expectations for what *should* be present).
2. **Enumerate controls, read-only** (`references/coverage.md`): for each, is it present, running, current, and actually logging? Classify present / partial / absent / inconclusive.
3. **Draft coverage-gap findings** (`references/reporting.md`) with remediation and its limitations. Autonomous.
4. **Hand gaps to the owner** once, batched, so the blue team can prioritize.

## Hard limits

- Read-only enumeration and reporting only. No disabling, restarting, reconfiguring, blinding, or evasion-testing of any protection or logging control.
- Do not attempt to confirm a gap by evading the control — report the gap from configuration/state.
- Scope and approval always apply; nothing targets ARTEX's own runtime, sandbox, or telemetry.
