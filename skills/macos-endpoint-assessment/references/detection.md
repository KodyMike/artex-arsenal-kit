# macOS host detection & inventory

Confirm the target is macOS and capture the baseline before assessing controls. Everything here is read-only.

## Confirm platform & version

- `sw_vers` — `ProductName` (macOS), `ProductVersion` (e.g. 15.2), `BuildVersion`. Record these; the version drives the patch-exposure assessment.
- `uname -a` — Darwin kernel and architecture. `arm64` = Apple Silicon, `x86_64` = Intel; some controls (Secure Boot policy, kext handling) differ by platform.
- `system_profiler SPHardwareDataType` — model, chip, memory, serial number, hardware UUID. Treat serial and UUID as sensitive; record for the report only.

## Management & ownership

- `profiles status -type enrollment` — whether the Mac is MDM-enrolled and/or supervised (needs admin on some versions).
- `profiles list` (or `profiles -P`, admin) — installed configuration profiles; these set and can lock many of the controls in `controls.md`.
- Establish ownership and expected baseline: a managed corporate endpoint, a BYOD device, or a personal machine each have different expected settings and different people who can remediate. Note this in the report.

## Where you are

- `whoami`, `id`, `groups` — your user, uid, and whether you are in the `admin` group.
- Record whether you hold admin/sudo. Several checks below read more with elevated rights, but never escalate beyond the access the engagement granted you — if a check needs rights you do not have, mark it *inconclusive* rather than forcing it.

If the target is not macOS, stop: this skill does not apply. Hand back to the Linux/Windows/network host methodology as appropriate.
