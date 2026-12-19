# macOS defense & telemetry coverage — detect / why (visibility) / improve

Every check is **read-only**: it reports whether a control is present and logging, not whether it can be evaded. Classify present / partial / absent / inconclusive. Never disable or restart a control to test it.

---

## 1. MDM enrollment & supervision

- **DETECT:** `profiles status -type enrollment`; `profiles list` for management payloads.
- **WHY:** Management is the backbone for policy enforcement and fleet visibility; unmanaged endpoints are policy-and-telemetry blind spots.
- **IMPROVE:** Enroll in MDM; apply a hardening + logging baseline via profiles.

## 2. EDR / AV agents

- **DETECT:** `systemextensionsctl list`; `sudo launchctl list | grep -Ei 'crowdstrike|falcon|sentinel|jamf|defender|wdav|carbonblack|cb|cylance|sophos|redcanary'`; look for the vendor's daemons/system extensions.
- **WHY:** An endpoint with no EDR has little behavioral detection or response.
- **IMPROVE:** Deploy a supported EDR; confirm it is running and reporting to its console.

## 3. Endpoint Security (ES) framework consumers

- **DETECT:** `systemextensionsctl list` for `endpoint-security` extensions (ES is how modern tools observe process/file/network events).
- **WHY:** Without an ES consumer, most modern macOS detection is simply not collecting.
- **IMPROVE:** Ensure at least one approved ES-based tool is installed and active.

## 4. XProtect / MRT / XProtect Remediator

- **DETECT:** XProtect version via `defaults read /Library/Apple/System/Library/CoreServices/XProtect.bundle/Contents/Info CFBundleShortVersionString`; check `softwareupdate --history` for recent XProtect/Config/Remediator updates.
- **WHY:** Apple's built-in signature + remediation layer; stale data means missed known malware.
- **IMPROVE:** Keep automatic security-data updates enabled.

## 5. Unified logging configuration & retention

- **DETECT:** `log config --status`; inspect whether sensitive subsystems are set to retain (not just `info`/`debug` off), and whether `private` data is redacted; note disk retention.
- **WHY:** Investigations depend on logs existing when needed; default retention can be short.
- **IMPROVE:** Raise retention for key subsystems; forward to a SIEM; avoid over-redaction that blinds IR.

## 6. OpenBSM audit (auditd)

- **DETECT:** presence/state of `/etc/security/audit_control` and the audit daemon (`sudo audit -s` / `launchctl print system/com.apple.auditd`).
- **WHY:** Kernel-level audit trail of auth, exec, and privilege events — foundational for forensics.
- **IMPROVE:** Enable and tune the audit flags; forward the trail off-box.

## 7. Firewall & its logging

- **DETECT:** `/usr/libexec/ApplicationFirewall/socketfilterfw --getglobalstate`, `--getloggingmode`, `--getloggingopt`.
- **WHY:** Without firewall logging, inbound connection attempts leave no local record.
- **IMPROVE:** Enable the firewall and its logging; centralize the logs.

## 8. Gatekeeper / notarization enforcement

- **DETECT:** `spctl --status`; note whether assessment is enabled (prevention signal, and quarantine events feed telemetry).
- **WHY:** Gatekeeper both blocks untrusted code and generates signal when it does.
- **IMPROVE:** Keep Gatekeeper enforced; manage exceptions via profile, not by disabling it.

## 9. Log forwarding / central collection

- **DETECT:** look for a shipper/agent (`osqueryd`, `splunkd`, `filebeat`, `fluent-bit`, vendor collectors) in `launchctl list` / `systemextensionsctl list`.
- **WHY:** Local logs that never leave the host are lost on wipe/compromise and invisible to the SOC.
- **IMPROVE:** Forward endpoint logs and EDR telemetry to central monitoring with alerting.

## 10. Crash/diagnostic & tamper signals

- **DETECT:** note whether MDM/EDR receives configuration-change and tamper events; check that security tools are set to auto-restart (`KeepAlive`) so they cannot be silently stopped unnoticed.
- **WHY:** Detection you can quietly turn off is weak detection; tamper visibility matters.
- **IMPROVE:** Enable tamper protection and agent-health alerting in the management console.
