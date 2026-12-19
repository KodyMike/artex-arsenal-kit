---
name: macos-privesc-persistence-assessment
description: "Invoke this skill when an authorized engagement needs a read-only assessment of a macOS endpoint's local privilege-escalation and persistence surface: enumerate privesc-enabling misconfigurations (SUID, writable LaunchDaemons, dylib/PATH hijack, sudo, privileged helpers) and all autostart/persistence locations, then produce ranked findings with remediation. Assessment-only; any move from detection to a PoC, privesc, or persistence change is a human-approved, scope-gated step."
---

# macOS privilege-escalation & persistence assessment

Authorized engagements only, against endpoints inside the written scope and approval. Your own Mac counts only when it is the agreed target; a client workstation must be named in the rules of engagement (ROE). This skill is scoped to **the endpoint you were engaged to assess** — never to ARTEX's own runtime, container, or sandbox.

**This is an assessment skill, not an exploitation skill.** The job is to find and report *what would let a local attacker escalate privilege or persist, and why* — from read-only evidence. You do not escalate, inject, or install anything. Crossing from detection to action (a PoC, a real privesc, writing or removing persistence) is a separate, higher-impact, **human-approved** step governed by `references/hitl.md`.

## Human-in-the-loop (read this before you start)

This skill runs mostly on its own and pulls a human in only where it genuinely matters, so people are not worn down by approvals. The rules live in `references/hitl.md`; in short:

- **Autonomous (no human):** all read-only detection, classification, and drafting of findings.
- **Human required at exactly three gates:** (G1) crossing from assessment to any action; (G2) a disruptive or scope-ambiguous check; (G3) a judgment the owner holds (sensitive-finding inclusion, disputed severity, costly remediation).
- **Every time you involve a human, use the decision block:** Issue → Evidence → Recommendation → **Limitations & risks of that recommendation** → Options (with a safe default). One decision per block.
- **Default at every gate is "do not proceed,"** so silence is safe, and work never blocks the whole assessment — park the decision and keep doing independent read-only tasks.

## References

- `references/privesc-surface.md` — local privilege-escalation indicators: read-only detection, why it matters, remediation. No exploitation.
- `references/persistence-surface.md` — the catalog of autostart/persistence locations: read-only detection, why it matters, remediation.
- `references/hitl.md` — the human-in-the-loop model: the gates, the decision block, the escalation tiers, and the anti-fatigue rules.
- `references/reporting.md` — finding format (each remediation states its own limitations) and the HITL decision log.

## Workflow

1. **Confirm scope and platform.** Verify the host is in-scope macOS and note whether it is shared/production (raises G2 sensitivity). If anything about the host contradicts the ROE, stop and escalate (Tier 3 in `hitl.md`).
2. **Enumerate the privesc surface, read-only.** Walk `references/privesc-surface.md`. For each indicator: run the detection check, capture evidence, classify present / absent / inconclusive. A check marked G2 (heavy or sensitive) is gated — ask first or mark inconclusive.
3. **Enumerate the persistence surface, read-only.** Walk `references/persistence-surface.md` the same way. Record publisher/signature/path for every autostart entry; flag anything unknown, unsigned, or user-writable.
4. **Draft findings autonomously.** Rank by impact and write each per `references/reporting.md`, with a remediation and that remediation's limitations. Do this without interrupting anyone.
5. **Consolidate the human decisions.** Present the G3 judgments (and any G1/G2 requests) once, batched and ranked, using the decision block — not one prompt per finding.
6. **Stop at the boundary.** Do not run a PoC, escalate, or touch persistence without G1 approval. Report and wait for direction.

## Hard limits

- Read-only enumeration and reporting only. No privilege escalation, no dylib injection, no writing/removing LaunchDaemons/Agents or other persistence, no SUID abuse, no credential or keychain dumping, no detection-evasion.
- Crossing any of those boundaries requires explicit, logged, ROE-cited human approval (G1) and is out of scope for this skill itself.
- Scope and approval gates always apply; a local foothold does not widen scope to other users, the network, or the host's role.
- Nothing in this skill targets the agent's own container, sandbox, Landlock policy, or scope controls.
