---
name: system-health
description: >
  Check system health including CPU, memory, disk usage, and running processes.
  Use when the user asks about system status, performance, resource usage,
  machine health, or wants to know if their computer is running well. Also use
  when they mention slow performance or want to diagnose system issues.
compatibility: Designed for macOS (Darwin). Requires access to shell commands.
---

# System Health Check

Run a comprehensive health check of the user's system and present results in a
clear, actionable format.

## Steps

1. **Collect system info** — Run each command and capture the output:

   ```bash
   # System identity
   uname -a

   # CPU cores
   sysctl -n hw.ncpu

   # Load average
   uptime

   # Memory pressure (macOS)
   memory_pressure | head -3

   # Disk usage for main volume
   df -h / | tail -1

   # Top 5 processes by CPU
   ps aux | sort -rk 3 | head -6

   # Top 5 processes by Memory
   ps aux | sort -rk 4 | head -6
   ```

2. **Interpret and format** — Present results as a summary table:

   | Metric | Value | Status |
   |--------|-------|--------|
   | CPU Cores | N | — |
   | Load Average (1m) | X.XX | ✅ / ⚠️ / 🔴 |
   | Memory Pressure | level | ✅ / ⚠️ / 🔴 |
   | Disk Usage | XX% | ✅ / ⚠️ / 🔴 |

3. **Status thresholds**:
   - ✅ Normal: metric < 70%
   - ⚠️ Warning: metric between 70-90%
   - 🔴 Critical: metric > 90%
   - For load average: compare against CPU core count (load > cores = ⚠️)

4. **Top resource consumers** — List the top 3 processes by CPU and memory.

5. **Recommendations** — If any metric is ⚠️ or 🔴, suggest specific actions:
   - High CPU → identify the process, suggest killing or restarting
   - High memory → suggest closing heavy apps
   - High disk → suggest running `du -sh ~/* | sort -rh | head -10` to find large dirs

## Gotchas

- `vm_stat` on macOS reports memory in **pages** (each page = 4096 bytes).
  Multiply page count × 4096 to convert to bytes.
- `ps aux` on macOS (BSD) does NOT support `--sort`. Use `ps aux | sort -rk 3`
  to sort by CPU column instead.
- Load average above the **number of CPU cores** means the system is overloaded.
  A load of 4.0 on a 4-core machine is at full capacity, not 25%.
- `memory_pressure` is macOS-specific. On Linux, use `free -h` instead.
- Disk usage percentage from `df` refers to the main volume — external or
  network drives are not included unless explicitly checked.
