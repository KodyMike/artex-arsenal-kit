# Coordinated disclosure to Apple

The goal is a fix. That means a clear report, through Apple's channel, kept private until a fix ships.

## Where to report

- **Apple Security Bounty** — submit through Apple's Security Research portal (security.apple.com). This is the path for a fix and potential bounty.
- **Apple Product Security** — `product-security@apple.com` for security issues; use Apple's published PGP key to encrypt sensitive details and the PoC.
- Do not file platform security bugs only through ordinary Feedback/bug-report channels; use the security path.

## What a strong report contains

- **Title & summary:** the boundary affected (TCC/SIP/Gatekeeper/…) and the security impact in one or two lines.
- **Affected versions & environment:** exact macOS build(s) (`sw_vers`), hardware/arch, and any required configuration.
- **Preconditions:** what access/state is assumed (e.g. local unprivileged code execution).
- **Reproduction steps:** precise, ordered, minimal — what Apple runs to see it.
- **Proof of concept:** the minimal PoC from the lab (see below), plus the captured evidence (logs, before/after state, a short recording).
- **Impact:** what a boundary cross lets an attacker achieve.
- **Suggested root cause / fix (optional):** often speeds triage.

## Handling the PoC responsibly

- Keep it **minimal** — enough to prove the specific flaw, no more. Not a general tool, no persistence, no data exfiltration.
- Send it **only** to Apple, encrypted. Do not publish it, post it, or share it while the issue is unfixed.
- It is the researcher's private artifact; it does not belong in the kit, a public repo, or a chat with third parties.

## Timeline & embargo

- Let Apple acknowledge, triage, and fix before any public detail. Coordinated disclosure means you hold publication until a patch is available (and typically until Apple's advisory credits it).
- Agree on timing with Apple; if you intend to publish or present later, coordinate the date and honor the embargo.
- A CVE is usually assigned via Apple's advisory for the fix; request/confirm credit through the bounty case.

## What not to do

- Do not test or "prove impact" on production systems, real users, or third-party data — lab only (`hitl.md`).
- Do not release, sell, or trade the exploit; do not disclose publicly before the fix.
- Do not expand a single bug into a persistence/evasion toolkit — that is neither necessary for the report nor within this skill.

## If it turns out not to be an Apple bug

If the issue is in third-party software, redirect to that vendor's disclosure process; if it is a configuration weakness rather than a platform flaw, it belongs in the relevant assessment skill's report, not an Apple submission.
