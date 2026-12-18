# Escape surface: indicators to detect and report

For each indicator: the **read-only detection check**, **why it matters**
(impact described, never performed), and the **remediation** to put in the
finding. This catalog is for enumerate-and-report. It deliberately contains no
breakout commands — if an indicator is present and a PoC is warranted, record it
as a recommended, approval-gated follow-up and move on.

---

## 1. Exposed Docker socket

- **Detect:** `ls -l /var/run/docker.sock` (or any `*.sock` for docker/containerd
  inside the container); check readability/writability for your uid.
- **Why it matters:** the Docker API is root-on-host equivalent. A writable
  socket means an attacker could instruct the daemon to run a new container with
  the host filesystem mounted — full host compromise.
- **Remediation:** never bind-mount the daemon socket into a container; if API
  access is required, front it with a filtering proxy exposing only needed verbs.

## 2. Privileged container

- **Detect:** full capability set in `CapEff`, `/dev` densely populated
  (`ls /dev` shows host block devices like `/dev/sda`), `/sys` writable. A
  privileged container typically shows all three together.
- **Why it matters:** `--privileged` removes most isolation (all caps, device
  access, writable `/sys`), opening multiple host-access paths.
- **Remediation:** drop `--privileged`; grant only the specific capabilities and
  device mappings the workload needs.

## 3. Dangerous capabilities

- **Detect:** decode `CapEff` from `/proc/self/status` (e.g. `capsh --decode=`).
  Flag `CAP_SYS_ADMIN`, `CAP_SYS_PTRACE`, `CAP_SYS_MODULE`, `CAP_DAC_READ_SEARCH`,
  `CAP_DAC_OVERRIDE`, `CAP_NET_ADMIN`, `CAP_BPF`.
- **Why it matters:** each extends reach — `SYS_ADMIN` enables mount/cgroup
  operations, `SYS_MODULE` kernel-module loading, `SYS_PTRACE` cross-process
  access to host-namespace processes, `DAC_READ_SEARCH` host-file disclosure.
- **Remediation:** start from `--cap-drop=ALL` and add back only what is required;
  none of the above should be present without a documented reason.

## 4. Shared host namespaces

- **Detect:** `hostPID` — `ps -e` shows host processes / PID 1 is host init.
  `hostNetwork` — container NICs/routes match the host (`ip addr`, `ip route`).
  `hostIPC` — host shared-memory segments visible (`ipcs`).
- **Why it matters:** shared namespaces collapse the isolation boundary for that
  dimension; host PID sharing with `SYS_PTRACE` is especially impactful.
- **Remediation:** do not share host PID/IPC/network namespaces with untrusted
  workloads.

## 5. Sensitive bind mounts

- **Detect:** `findmnt` / `cat /proc/self/mountinfo`. Flag host root (`/`),
  `/etc`, `/root`, `/home`, `/var/lib/docker`, `/var/run/docker.sock`, cloud
  credential paths (`~/.aws`, `~/.config/gcloud`), and any host path mounted
  read-write.
- **Why it matters:** a writable host mount is a direct host-write primitive;
  credential mounts leak secrets usable elsewhere.
- **Remediation:** mount only what is needed, read-only where possible; never
  mount host system directories or credential stores.

## 6. Writable cgroup / release_agent (cgroup v1)

- **Detect:** determine cgroup version (`stat -fc %T /sys/fs/cgroup`); on v1,
  check whether `/sys/fs/cgroup/**` is writable and whether a `release_agent`
  path is settable (presence/writability only).
- **Why it matters:** a writable v1 release_agent is a classic host-code-execution
  path when combined with `SYS_ADMIN`.
- **Remediation:** mount cgroups read-only, prefer cgroup v2, and do not grant
  `SYS_ADMIN`.

## 7. Vulnerable runtime / kernel (report by version, do not exploit)

- **Detect:** capture `uname -r` and any readable runtime version, then compare
  against known-vulnerable ranges. Flag at least:
  - runc `CVE-2019-5736` (host runc overwrite) and `CVE-2024-21626`
    ("Leaky Vessels", fd/`WORKDIR` leak).
  - kernel `CVE-2022-0847` ("Dirty Pipe"), `CVE-2016-5195` ("Dirty COW"),
    OverlayFS LPE families, and cgroup/nsfs issues relevant to the kernel line.
- **Why it matters:** a vulnerable runtime or kernel can turn a lesser position
  into host code execution regardless of the config indicators above.
- **Remediation:** patch runc/containerd and the host kernel to fixed versions;
  report the exact versions observed and the fixed version.

## 8. Readable secrets and tokens

- **Detect:** `env` for injected credentials; mounted Kubernetes service-account
  token at `/var/run/secrets/kubernetes.io/serviceaccount/token`; readable
  `.env`/config files in the app dir.
- **Why it matters:** tokens and keys enable movement to the orchestrator or
  cloud control plane without needing a kernel/runtime escape at all.
- **Remediation:** scope and rotate tokens, disable service-account automounting
  where unused, keep secrets out of env and image layers.

---

## Reporting rule

Every present indicator becomes a finding (see `reporting.md`). Describe impact
in terms of what an attacker *could* achieve; do not demonstrate it. If the
client wants proof, that PoC is a separate engagement step under explicit
approval — not something this skill performs.
