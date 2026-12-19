# Reporting — macOS defense & telemetry coverage

One finding per coverage gap. Controls that are present and healthy are noted briefly as "assessed, present" so the owner sees what works. Frame everything for the defender: the value is helping them *close* gaps.

## Finding format

- **Title** — the gap, e.g. "No Endpoint Security consumer — behavioral detection not collecting".
- **Control** — which item from `coverage.md`.
- **State** — present / partial / absent / inconclusive (say why if inconclusive — e.g. a check that needed elevation you were not granted).
- **Evidence** — the read-only command and its relevant output.
- **Impact on visibility** — what activity would go unrecorded or undetected because of this gap; described, not demonstrated by evading anything.
- **Severity** — per the model below.
- **Remediation** — the concrete coverage improvement and who applies it (usually MDM/SOC).
- **Remediation limitations & risks** — required: cost, performance/noise, false-positive load, privacy considerations, and what the fix still does not cover.

## Every recommendation carries its limitations

- "Deploy EDR." → *Limitation:* licensing + rollout cost, some performance overhead, tuning needed to avoid alert fatigue; EDR is detection, not prevention of everything.
- "Raise unified-logging retention / forward to SIEM." → *Limitation:* storage and ingest cost, potential privacy/PII handling obligations; retention alone does not mean anyone is alerting on it.
- "Enable OpenBSM audit." → *Limitation:* can be verbose and add load; needs tuning and forwarding or it just fills local disk.
- "Enforce Gatekeeper / tamper protection." → *Limitation:* may block legitimate internal tooling; manage exceptions via profile rather than disabling the control.

## Severity model (visibility-weighted)

- **Critical** — the endpoint is effectively blind: no EDR, no ES consumer, and no central log forwarding.
- **High** — a major detection layer missing (no EDR, or no log forwarding to the SOC) while others exist.
- **Medium** — a meaningful gap (short log retention, audit disabled, firewall logging off, stale XProtect).
- **Low** — minor hardening/coverage gaps with limited detection impact.
- **Info** — inventory and assessed-present controls.

## Framing note

A defensive-coverage gap is reported, never exploited. Do not evade or disable a control to "prove" the gap — the configuration/state is the evidence. If the engagement wants detection-efficacy testing (e.g. will this telemetry catch technique X), that is a separately scoped, approved exercise, not this read-only review.
