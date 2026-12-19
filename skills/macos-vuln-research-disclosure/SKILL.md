---
name: macos-vuln-research-disclosure
description: "Invoke this skill for authorized macOS vulnerability research aimed at coordinated disclosure to Apple: map the attack surface of Apple's security boundaries (TCC, SIP, Gatekeeper, sandbox, XPC/entitlements, dylib loading), study past bypass classes by CVE, form and instrument a hypothesis, and validate findings with a minimal PoC on a throwaway VM. Human-approved before any control is tripped. Methodology and disclosure only — no shipped exploits, dumping, implants, or evasion."
---

# macOS vulnerability research & coordinated disclosure

For authorized macOS security research whose purpose is to **find a vulnerability in an Apple security boundary and report it to Apple so it gets fixed**. Work on systems you own or are authorized to test — ideally a dedicated, throwaway research VM, never a production or third party's machine. This skill is scoped to Apple's platform boundaries; it is not for attacking third-party software, user data, or ARTEX's own runtime/sandbox.

**Research and disclosure, not weaponization.** The deliverable is a *documented vulnerability* and a *minimal proof it exists*, handed to Apple. This skill guides the hunt and the report. It does not provide, and you must not produce from it, turnkey bypass exploits, credential-dumping tools, persistence implants, or detection-evasion — those are neither needed to get a fix nor appropriate to carry. A bypass is proven with the smallest demonstration that convinces Apple, on an isolated VM, then documented and stopped.

## Human-in-the-loop

Research is read/observe-heavy and mostly autonomous; the human gate sits at the moment you would actually *trip a control*. Full model in `references/hitl.md`:

- **Autonomous:** attack-surface mapping, reading how a subsystem works, studying prior CVE classes, instrumenting and observing, forming a hypothesis, drafting the report.
- **G1 (human-approved, default "do not"):** executing a PoC that actually bypasses a control — permitted only on an isolated throwaway VM/snapshot, logged, and reverted after. Never on production or a real user's data.
- **G2:** anything that would touch a non-lab system, real user data, or a third-party service.
- **G3:** disclosure judgments — what to send Apple, timing, and any public mention.
- Use the decision block (Issue → Evidence → Recommendation → **Limitations & risks** → Options, safe default) and the anti-fatigue rules.

## References

- `references/research-surface.md` — the Apple security boundaries: what each protects, its attack surface, and past bypass *classes* by concept and CVE (research leads, not exploit recipes).
- `references/methodology.md` — the research loop: safe lab, instrumentation, hypothesis → observation → minimal validation, and scope discipline.
- `references/hitl.md` — the gates (especially the PoC gate), the decision block, and anti-fatigue rules.
- `references/disclosure.md` — Apple Security Bounty / Product Security coordinated-disclosure workflow: what to send, timelines, embargo, CVE, handling the PoC responsibly.

## Workflow

1. **Set up a safe lab.** A dedicated throwaway VM or a snapshot you can revert. Never research on production or someone else's machine.
2. **Map the surface and study the class** (`research-surface.md`). Pick one boundary; learn how it works and where prior bypasses in its class came from.
3. **Instrument and observe** (`methodology.md`). Watch the subsystem with read-only tooling; form a specific, testable hypothesis.
4. **Validate minimally — G1.** Only with approval and only on the lab VM, run the smallest PoC that shows the boundary is crossed. Capture evidence, then revert the snapshot. Do not generalize it into a reusable tool.
5. **Document for Apple** (`disclosure.md`): affected versions, environment, clear repro, impact, and the minimal PoC.
6. **Disclose coordinately.** Submit to Apple, respect the embargo until a fix ships, and keep the PoC private until then.

## Hard limits

- No turnkey/weaponized exploits, no credential dumping, no persistence implants, no detection/EDR evasion — not produced here and not carried out of here.
- A PoC is the minimal proof of the specific bug, run only on an isolated lab VM with G1 approval, then reverted; it is the researcher's private artifact, not a kit deliverable.
- Never research on production systems, a real user's machine, or third-party data. Attack only Apple's boundaries, within authorization.
- Nothing in this skill targets ARTEX's own runtime, container, sandbox, Landlock policy, or scope controls.
