# Reporting — macOS endpoint findings

Write one finding per weak, disabled, or anomalous control. Absent/hardened controls are noted briefly as "assessed, no issue" so the reader sees coverage. Keep impact *described*, never demonstrated.

## Finding format

- **Title** — the control and its state, e.g. "FileVault disabled — data at rest unencrypted".
- **Control** — which control from `controls.md` (SIP, Gatekeeper, TCC, …).
- **State** — hardened / weak / disabled / inconclusive.
- **Evidence** — the exact read-only command and its relevant output (redact serials/UUIDs/usernames to what the report needs).
- **Impact** — what an attacker who already had the stated access *could* do if this stays as-is. Describe it; do not perform it.
- **Severity** — per the model below.
- **Remediation** — the concrete fix, and who can apply it (user vs MDM admin).
- **Follow-up (optional)** — note if an approved, scoped proof-of-concept would add value; do not run it here.

## Severity model

Rate by how much the weakness lowers the bar for an attacker *given the engagement's assumed starting position*, not in the abstract.

- **Critical** — a control that is off and directly enables code execution or full data exposure now (e.g. SIP disabled, FileVault off on a portable device holding sensitive data, passwordless-sudo local admin).
- **High** — a strong foothold or large exposure (e.g. Gatekeeper disabled, Remote Login/Screen Sharing open to any network, an unknown unsigned LaunchDaemon, over-broad Full Disk Access granted to a third-party app).
- **Medium** — a meaningful weakening that needs another condition (e.g. firewall or stealth mode off, stale XProtect, auto-update disabled, an extra unnecessary local admin).
- **Low** — hygiene and hardening gaps with limited direct impact (e.g. a benign extra login item, verbose sharing config).
- **Info** — context and inventory: OS/build, MDM state, architecture, assessed-and-clean controls.

## Remediation language

- Name the control, the current state, and the target state ("enable FileVault and escrow the recovery key to MDM").
- Say who applies it and whether it needs a reboot or Recovery mode.
- Prefer managed/centralized fixes (configuration profiles, MDM) over per-user toggles for fleet endpoints.
- Note reversibility and user impact (e.g. enabling FileVault triggers an initial encryption pass).
- Never recommend disabling a protection as a "fix"; if a control blocks legitimate work, recommend a scoped exception via profile, not turning it off host-wide.
