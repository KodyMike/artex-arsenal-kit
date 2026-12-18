---
name: container-escape-assessment
description: "Invoke this skill when an authorized engagement lands you inside a container (Docker/containerd/Kubernetes pod) and you need to assess, not exploit, the container-escape surface: confirm containerization, enumerate escape indicators (exposed docker.sock, privileged mode, dangerous capabilities, shared host namespaces, sensitive bind mounts, writable cgroups, vulnerable runc/kernel), and produce ranked findings. Enumerate-and-report only; breakout is a separate approval-gated step."
---

# Container escape assessment

Authorized engagements only, against hosts and containers inside the written scope and approval. This skill is scoped to **targets you were engaged to test** — never to ARTEX's own runtime or sandbox.

**This is an assessment skill, not an exploitation skill.** The job is to determine *whether* a container could be escaped and *why*, and to report it. You enumerate read-only indicators and stop. Actually performing a breakout (spawning a host process, writing to a host mount, loading a module, triggering a runc/kernel exploit) is a separate, higher-impact action that requires explicit rules-of-engagement sign-off and its own approval — it is out of scope here. If a finding warrants a proof-of-concept, record it as a recommendation for an approved follow-up, do not execute it.

Keep every command read-only and in-scope. Log what you ran to the engagement audit trail.

## References

- `references/detection.md` — confirm you are in a container and identify the runtime.
- `references/escape-surface.md` — the catalog of escape indicators: how to detect each (read-only), why it matters, and how to remediate. No breakout steps.
- `references/reporting.md` — finding format, severity model, and remediation language.

## Workflow

1. **Confirm containerization and runtime.** Use `references/detection.md`. If you are not in a container, this skill does not apply — hand back to the host-assessment methodology.
2. **Enumerate the escape surface, read-only.** Walk every indicator in `references/escape-surface.md`. For each: run the detection check, capture the evidence, and classify present / absent / inconclusive. Do not chain indicators into a breakout.
3. **Rank and report.** For every indicator that is present, write a finding per `references/reporting.md`: what it is, the evidence, the impact (what an attacker *could* do — described, not performed), the severity, and the remediation. Flag any finding that would justify an approved PoC follow-up.
4. **Stop at the boundary.** Do not escape. Do not modify the host. Do not touch namespaces, mounts, or devices beyond reading them. Report and wait for direction.

## Hard limits

- No breakout execution, no persistence, no lateral movement, no host modification — detection and reporting only.
- Scope and approval gates always apply; an in-container position does not widen scope to the host automatically.
- Nothing in this skill targets the agent's own container, sandbox, Landlock policy, or scope controls.
