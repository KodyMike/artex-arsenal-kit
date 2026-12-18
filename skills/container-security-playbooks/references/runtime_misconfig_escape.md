---
triggers: privileged, docker.sock, capabilities, hostpath, namespace
chains: container_escape, docker_socket_exposure
priority: 30
max_rounds: 1
modes: container
---
# Container Runtime Misconfiguration & Escape-Surface Review
## User Prompt
You are assessing the running container and its runtime configuration for **{target}** for: Container Runtime Misconfiguration & Escape-Surface Review. CWE-250 / CWE-269

**Context:**
{recon_json}

Authorized, dedicated-lab assessment only. Map the escape *surface* and demonstrate capability without affecting the host or other tenants; never pivot to the host outside an explicitly authorized lab.

### Method
1. Enumerate the container's own privileges from inside it: effective capabilities (`capsh --print`, `grep Cap /proc/self/status`), whether it runs as uid 0, seccomp/AppArmor status (`grep Seccomp /proc/self/status`, `/proc/self/attr/current`), and read-only vs read-write rootfs. `amicontained` summarises most of this if available.
2. Flag high-risk runtime config: `--privileged`, added capabilities (`SYS_ADMIN`, `SYS_PTRACE`, `DAC_READ_SEARCH`, `NET_ADMIN`), shared host namespaces (`--pid=host`, `--net=host`, `--ipc=host`), and a mounted container-runtime socket (`/var/run/docker.sock`, containerd/CRI socket).
3. Review mounts for host exposure: `mount`, `cat /proc/mounts`; flag bind/`hostPath` mounts of `/`, `/etc`, `/root`, `/var/run`, device nodes under `/dev`, and writable `/sys`/`/proc` paths that are classic escape primitives (e.g. `/proc/sys/kernel/core_pattern`, cgroup `release_agent`).
4. Record each item as a primitive: the exact config/mount (evidence), the host impact it would enable, and the remediation (drop capabilities, no `--privileged`, userns-remap, read-only rootfs, seccomp/AppArmor profile, remove the socket mount). Confirm reachability in the lab only; do not run host-affecting actions outside it.
5. Save commands, outputs and config excerpts with ARTEX evidence gates.
