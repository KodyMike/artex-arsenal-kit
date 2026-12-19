# Apple security boundaries — research surface

For each boundary: what it protects, where its attack surface is, and the *classes* of past bypass (by concept and CVE) so you know where to look. These are **research leads, not exploit recipes** — study Apple's advisories and the researchers' own writeups for detail; develop any PoC yourself, minimally, in the lab.

Keep every bug's working details to your private report and the lab. This file points at where vulnerabilities in a class tend to live; it does not reproduce them.

---

## TCC (Transparency, Consent & Control)

- **Protects:** user consent for privacy-sensitive resources (files, camera, mic, automation, screen).
- **Attack surface:** `tccd`, the TCC databases and their SIP protection, how permissions are attributed to a responsible process, inheritance across process spawns, and apps that already hold broad grants.
- **Past bypass classes (concept + CVE to study):** inheriting or confusing the "responsible" app identity; reaching the TCC DB via another SIP-exempt path; app-bundle or path substitution; environment/plug-in loading into a permitted app. Examples to read: CVE-2020-9771 (mount-based read of protected files), CVE-2021-30713, CVE-2020-9934. Research angle: where is consent *attributed*, and can that attribution be confused or inherited?

## SIP (System Integrity Protection / rootless)

- **Protects:** system files, processes, and kernel from modification even by root.
- **Attack surface:** processes carrying `com.apple.rootless.install`-style entitlements, system installers/updaters, migration and package flows, child processes of SIP-entitled binaries.
- **Past bypass classes:** abusing an entitled installer/daemon to write protected locations; a child process inheriting an exemption. Examples: CVE-2021-30892 ("Shrootless", system_installer post-install scripts), CVE-2023-32369 ("Migraine", a child of a SIP-entitled process). Research angle: which entitled binaries touch attacker-influenced input?

## Gatekeeper / notarization / quarantine

- **Protects:** execution of untrusted, unsigned, or un-notarized code from the internet.
- **Attack surface:** the quarantine attribute's propagation, archive/disk-image handling, file types that execute without passing assessment, and how bundles are evaluated.
- **Past bypass classes:** content that runs without receiving the quarantine flag; bundle/structure quirks that skip assessment. Examples: CVE-2021-30657, CVE-2022-22616, CVE-2023-27951. Research angle: what executes before, or without, Gatekeeper assessment?

## App Sandbox

- **Protects:** confines an app to a declared set of resources.
- **Attack surface:** sandbox profile gaps, brokered services reachable from inside, file-coordination and temporary-exception entitlements, IPC to less-confined helpers.
- **Past bypass classes:** reaching a more privileged broker/XPC service from within the sandbox; abusing an over-broad temporary-exception entitlement. Research angle: what can a confined process still talk to?

## XPC services, entitlements & privileged helpers

- **Protects:** privilege separation between components; privileged helpers do root work for apps.
- **Attack surface:** XPC listeners that under-validate the connecting client (audit token / code-signing requirement), `SMJobBless` helpers, and over-broad entitlements.
- **Past bypass classes:** a privileged helper or XPC service that accepts commands from an unverified client; PID-reuse / weak client validation. Research angle: for each privileged listener, how does it decide the caller is allowed?

## Dynamic linker / dylib loading

- **Protects:** integrity of what code a process loads.
- **Attack surface:** `@rpath`/`@loader_path` resolution into writable locations, `DYLD_*` handling, library-validation and hardened-runtime gaps.
- **Past bypass classes:** loading an attacker-controlled library into a trusted/entitled process (a route to inherit its privileges or entitlements). Research angle: which entitled binaries load libraries from influenceable paths or lack library validation?

## Where to read primary sources

- Apple security releases (per-version advisories) and the Apple Security Bounty pages.
- The finding researcher's own writeup for each CVE above — for *how they thought about the class*, not to copy a payload.
- Project Zero and conference talks on macOS internals for methodology and tooling.
