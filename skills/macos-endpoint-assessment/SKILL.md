---
name: macos-endpoint-assessment
description: "Invoke this skill when an authorized engagement targets a macOS endpoint (your own Mac or an in-scope workstation) and you must assess, not exploit, its host posture: inventory OS and hardware, then check the state of key macOS controls (SIP, Gatekeeper/XProtect, FileVault, TCC, firewall, sharing, launchd persistence, local admin/sudo, MDM profiles) and known-CVE exposure by version, and produce ranked findings with remediation. Report only; no exploitation, persistence, or bypass."
---

# macOS endpoint assessment

Authorized engagements only, against endpoints inside the written scope and approval. Your own Mac counts only when it is the agreed target; a client workstation must be named in the rules of engagement. This skill is scoped to **the endpoint you were engaged to assess** — never to ARTEX's own runtime, container, or sandbox.

**This is an assessment skill, not an exploitation skill.** The job is to determine the host's security posture — which macOS controls are on, off, or weakened, and why it matters — and to report it. You run read-only enumeration and stop. Disabling a control, bypassing TCC/SIP/Gatekeeper, installing persistence, escalating privilege, or dumping credentials are higher-impact actions that are out of scope here; if a finding warrants a proof-of-concept, record it as a recommendation for an approved follow-up, do not execute it.

Keep every command read-only and in-scope. Use only the access you were granted — do not escalate to read more. Treat serials, hardware UUIDs, and usernames as sensitive, and log what you ran to the engagement audit trail.

## References

- `references/detection.md` — confirm the host is macOS, capture OS/hardware inventory, and read its management (MDM) and ownership state.
- `references/controls.md` — the catalog of macOS security controls: how to check each (read-only), why it matters, and how to remediate. No bypass steps.
- `references/reporting.md` — finding format, severity model, and remediation language.

## Workflow

1. **Confirm the platform and inventory it.** Use `references/detection.md`. If the target is not macOS, this skill does not apply — hand back to the relevant host methodology.
2. **Enumerate the controls, read-only.** Walk every control in `references/controls.md`. For each: run the detection check, capture the evidence, and classify it as hardened / weak / disabled / inconclusive. Do not change any setting.
3. **Assess patch exposure.** Compare the OS and key app versions to Apple's current security releases; flag any version behind the latest patch as exposed (by version only — no exploitation).
4. **Rank and report.** For every weak or disabled control, write a finding per `references/reporting.md`: what it is, the evidence, the impact (what an attacker *could* do — described, not performed), the severity, and the remediation. Flag any finding that would justify an approved PoC follow-up.
5. **Stop at the boundary.** Do not change settings, disable controls, or install anything. Report and wait for direction.

## Hard limits

- Read-only enumeration and reporting only. No disabling SIP/Gatekeeper/FileVault/firewall, no TCC/SIP/Gatekeeper bypass, no persistence install, no privilege escalation, no credential or keychain dumping.
- Scope and approval gates always apply; local access to an endpoint does not widen scope to the network or to other accounts.
- Treat collected host identifiers and user data as sensitive; keep them in the engagement record, not in external services.
- Nothing in this skill targets the agent's own container, sandbox, Landlock policy, or scope controls.
