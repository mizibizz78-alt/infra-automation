# DevOps Infrastructure Provisioning & Configuration Automation — Phase 1

Define virtual machines interactively and simulate provisioning in Python.
The simulator logs each machine without creating virtual machines or cloud resources.
Pydantic validates the definitions before Python saves them in `configs/instances.json`.

## Setup and execution

On Linux with Python 3.11+, venv and Bash, run these commands from the repository root.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python infra_simulator.py
```

Enter a unique machine name, Ubuntu or CentOS, CPU and RAM. Repeat for each
machine, then enter `done`. Confirm replacement if you want to change existing
definitions. Invalid entries are rejected and can be entered again.

Python calls `scripts/setup_nginx.sh` once after simulated provisioning.
**Nginx setup affects the local Linux host.** Press Enter to skip system changes.
Only answer `y` in an authorized root session on a trusted Linux host.
The script reuses an existing installation or installs Nginx with apt-get,
dnf or yum. It checks the configuration and starts and verifies the service.
Starting Nginx may expose a local web server.

## Example run

Log timestamps and levels are omitted here. See `logs/provisioning.log` for details.

```text
Enter machine name (or 'done' to finish): web-server
Enter OS (Ubuntu/CentOS): Ubuntu
Enter CPU (e.g., 2vCPU): 2vCPU
Enter RAM (e.g., 4GB): 4GB
Enter machine name (or 'done' to finish): done
Saved configs/instances.json
Simulated provisioning started.
Provisioning web-server: Ubuntu, 2vCPU, 4GB (simulated)
Simulated provisioning completed.
Install or start Nginx on THIS LOCAL LINUX HOST? [y/N] n
Local Nginx setup skipped. No system changes made.
```
