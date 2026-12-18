# macOS security controls — detect / why it matters / remediate

Walk every control. Each check is **read-only**: it reports state, it does not change it. Classify each as hardened / weak / disabled / inconclusive and record the evidence. Never disable or bypass a control to "prove" it — the detection output is the evidence.

---

## 1. System Integrity Protection (SIP)

- **DETECT:** `csrutil status` (reports `enabled` / `disabled`, or a custom config).
- **WHY IT MATTERS:** SIP protects system files, processes, and kernel extensions from modification even by root. Disabled or partially-disabled SIP is a major weakening and often a sign of tampering or sloppy development setup.
- **REMEDIATION:** Re-enable from Recovery with `csrutil enable`, then reboot. Investigate why it was off.

## 2. Gatekeeper & XProtect

- **DETECT:** `spctl --status` (Gatekeeper assessment enabled/disabled). XProtect version: `defaults read /Library/Apple/System/Library/CoreServices/XProtect.bundle/Contents/Info CFBundleShortVersionString` and check `softwareupdate --history` for recent XProtect/Config updates.
- **WHY IT MATTERS:** Gatekeeper blocks unsigned/unnotarized code and quarantined downloads; XProtect is the built-in signature-based malware screen. Gatekeeper disabled, or stale XProtect, lets untrusted binaries run.
- **REMEDIATION:** Keep Gatekeeper enabled (`spctl` assessment on); allow automatic security-data updates so XProtect stays current.

## 3. FileVault (full-disk encryption)

- **DETECT:** `fdesetup status`.
- **WHY IT MATTERS:** Without FileVault, data at rest is readable if the device is lost, stolen, or booted externally. Also check that the recovery key is escrowed per policy, not left with the user.
- **REMEDIATION:** Enable FileVault; escrow the recovery key to MDM or a managed location.

## 4. TCC (Transparency, Consent & Control) privacy grants

- **DETECT:** Review granted permissions under **System Settings → Privacy & Security** (Full Disk Access, Accessibility, Screen Recording, Developer Tools, Input Monitoring). On managed Macs, read PPPC profiles via `profiles list`. **Do not** read the TCC databases by bypassing their protection, and **do not** attempt a TCC bypass.
- **WHY IT MATTERS:** Over-broad grants — especially Full Disk Access, Accessibility, and Screen Recording to third-party or unknown apps — massively expand what a compromised app can do.
- **REMEDIATION:** Audit and revoke unnecessary grants; manage sensitive ones centrally via PPPC configuration profiles rather than ad-hoc user approval.

## 5. Application firewall

- **DETECT:** `/usr/libexec/ApplicationFirewall/socketfilterfw --getglobalstate` and `--getstealthmode`; list allowed apps with `--listapps`.
- **WHY IT MATTERS:** The socket firewall controls inbound connections; off (or every app allowed) exposes listening services. Stealth mode off makes the host trivially discoverable.
- **REMEDIATION:** Enable the firewall and stealth mode; review the allowed-app list and document every intentional listener.

## 6. Sharing & remote-access services

- **DETECT:** `sudo systemsetup -getremotelogin` (SSH), `sudo launchctl list | grep -Ei 'screensharing|smbd|ftp|RemoteManagement|rapportd'`, and `system_profiler SPNetworkDataType` / `SPFirewallDataType`.
- **WHY IT MATTERS:** Remote Login (SSH), Screen Sharing, Remote Management (ARD), and File Sharing are direct remote entry points; enabled-and-forgotten is a common foothold.
- **REMEDIATION:** Disable sharing services that are not needed; where required, restrict to named users and specific source networks, and require strong auth.

## 7. launchd & login-item persistence

- **DETECT (read-only listing):** enumerate `~/Library/LaunchAgents`, `/Library/LaunchAgents`, `/Library/LaunchDaemons`; `launchctl list`; login items via `osascript -e 'tell application "System Events" to get the name of every login item'`; and modern background items (**System Settings → General → Login Items & Extensions**, or `sfltool dumpbtm` with admin).
- **WHY IT MATTERS:** These are the standard autostart locations. Unknown, unsigned, or user-writable entries can be malware, a prior tester's implant, or an unmanaged auto-run. Record publisher/signature and path for each.
- **REMEDIATION:** Remove unrecognized items; alert immediately on anything that looks like an implant and preserve it for IR.

## 8. Local admin accounts & sudo

- **DETECT:** `dscl . -read /Groups/admin GroupMembership`; `dscl . -list /Users | grep -v '^_'` for human accounts; with admin, review `/etc/sudoers` and `/etc/sudoers.d/` (via `sudo visudo -c` / `sudo cat`) for `NOPASSWD` / `ALL` grants.
- **WHY IT MATTERS:** Excess local admins and passwordless sudo are ready-made privilege-escalation paths once any account is compromised.
- **REMEDIATION:** Keep local admins to a minimum, remove `NOPASSWD`, and require authentication for privilege elevation.

## 9. Software-update & patch posture

- **DETECT:** `softwareupdate --list`; `defaults read /Library/Preferences/com.apple.SoftwareUpdate AutomaticCheckEnabled AutomaticDownload CriticalUpdateInstall`; `defaults read /Library/Preferences/com.apple.commerce AutoUpdate`.
- **WHY IT MATTERS:** Pending OS and app updates usually close known, documented vulnerabilities; auto-update disabled means the gap persists.
- **REMEDIATION:** Enable automatic checks/downloads and install pending security updates; manage deferral windows via MDM rather than switching updates off.

## 10. Version-based known-CVE exposure (reference, not exploitation)

- **DETECT:** Compare `sw_vers` `ProductVersion` (and key app versions) against Apple's current security-releases list. Treat any version behind the latest security update for its track as exposed.
- **WHY IT MATTERS:** macOS has a documented history of Gatekeeper/notarization bypasses, SIP-protection bypasses (e.g. the 2023 "Migraine" class, fixed in a Ventura point release), and TCC bypasses — each addressed in a specific release. The assessable fact is the **version-to-patch gap**, not a working exploit.
- **REMEDIATION:** Update to the current patched release. Reference any relevant CVE **by number and fixed-version only**; confirm against Apple's advisories. Do not develop, carry, or run the exploit — that is a separate, approval-gated activity outside this skill.
