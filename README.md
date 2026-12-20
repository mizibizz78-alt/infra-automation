# Infrastructure automation · Phase 1

Define machines once, validate the batch, and rehearse a provisioning workflow without cloud credentials or costs. Python generates simulated IDs only. No VM exists, no SSH connection is made and no cloud API is called. The Bash stage previews **one operation on the computer running Python**, regardless of the number or OS of the simulated machines.

## Quick start

Use Python 3.11+, pip, venv, Git and Bash 4.2+ with uname. Run from the repository root. Runtime requires Pydantic 2. The development requirements also install pytest, pytest-cov and Ruff.

### Linux and WSL

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python infra_simulator.py --config configs/instances.example.json --dry-run
```

In WSL use a separate checkout and Linux virtual environment. The local target there is the WSL distribution.

### Windows PowerShell

Install Git for Windows with Git Bash. The CLI checks the standard Git installation first, then PATH. Use a working Python launcher or the full path to python.exe.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe infra_simulator.py --config configs/instances.example.json
```

For the remaining commands activate with `.\.venv\Scripts\Activate.ps1` or substitute the full venv executable. Native Windows supports previews only.

## Define and replay machines

```text
$ python infra_simulator.py
Name or done> web-server
OS (Ubuntu/CentOS)> ubuntu
CPU> 2
RAM (GB)> 4GB
Name or done> done
```

Repeat the four prompts to add machines. Invalid fields are retried individually. Entering done discards an incomplete entry. EOF or Ctrl+C cancels with exit 130. An empty batch exits 0 without service actions. Names use 1–63 ASCII letters, digits and internal hyphens and are unique after lowercasing. OS accepts Ubuntu or CentOS in any case. CPU accepts 1–128 and RAM accepts 1–1024, optionally with units.

```json
[
  {"name":"web-server","os":"Ubuntu","cpu":"2vCPU","ram":"4GB"},
  {"name":"db-server","os":"CentOS","cpu":"4vCPU","ram":"8GB"}
]
```

```bash
python infra_simulator.py --config configs/instances.json
python infra_simulator.py --debug --dry-run
python infra_simulator.py --help
```

Input paths resolve from the calling directory. Output paths are rooted at the project. The first save publishes a complete temporary file via a hard link. Identical definitions are reused. Type YES to replace a different valid snapshot atomically. Back up and repair malformed snapshots manually. Use a local filesystem supporting hard links and a single writer.

Expected example summary (paths abbreviated)

```text
Summary requested=2 simulated_running=2 failed=0 service=SUCCESS mode=dry-run config=.../configs/instances.json log=.../logs/provisioning.log
```

Dry-run success means the plan ran. Each run generates fresh sim- identifiers. A provisioning failure skips service setup for the batch. Operational errors return 1 and invalid CLI arguments return 2.

## Optional real local installation

**This changes the local Linux host and can expose a network service.** Use only an authorized, isolated Linux environment. Review the script, package sources, existing sites, listening ports and firewall first. Use a trusted, administrator-controlled checkout and environment. From a root shell there, run

```bash
.venv/bin/python infra_simulator.py --config configs/instances.example.json --apply
```

Type APPLY at the local-host prompt only if you intend to proceed. The script checks for Nginx before using apt-get, dnf or yum. It keeps existing site files, runs nginx -t, starts an inactive service via systemd or service and checks active status. Package hooks can start services during installation. Active status does not verify HTTP content. Changes are not rolled back on failure. Check package and service state before retrying after a timeout.

## Architecture

```mermaid
flowchart TD
    CLI[argparse] --> Input[Interactive prompts]
    CLI --> Config[JSON manager]
    Input --> Model[Pydantic Machine]
    Config --> Model
    Model --> Save[Validated snapshot]
    Save --> Provider[Provisioner protocol]
    Provider --> Mock[MockProvisioner]
    Mock -->|All running| Service[Service manager]
    Service -->|subprocess| Bash[Local Bash preview or confirmed apply]
    CLI --> Logs[Console and rotating log]
    Bash --> Logs
```

The CLI coordinates the batch. The provider receives validated objects and returns status, instance ID and any failure detail. Phase 2 can supply an AWSProvisioner with explicit credentials, cost controls and cleanup. Phase 3 can implement TerraformProvisioner with reviewed plans and state management. Future remote configuration needs a separate transport and target selection.

## Repository

```text
infra-automation/
  .github/workflows/ci.yml
  .gitattributes  .gitignore
  configs/instances.example.json  configs/instances.json (generated)
  logs/.gitkeep  logs/provisioning.log (generated)
  scripts/setup_nginx.sh
  src/
    __init__.py  machine.py  validator.py  input_handler.py
    config_manager.py  provisioner.py  service_manager.py  logger.py  exceptions.py
  tests/
    __init__.py  test_machine.py  test_validator.py  test_config_manager.py
    test_provisioner.py  test_service_manager.py  test_integration.py
  infra_simulator.py  pyproject.toml  requirements.txt  requirements-dev.txt
  README.md
```

## Verification and diagnostics

Run in an activated environment with Bash on PATH (Git Bash on Windows).

```bash
ruff check .
ruff format --check .
bash -n scripts/setup_nginx.sh
python -m pytest -q
```

GitHub Actions runs these checks on Ubuntu for pushes and pull requests with Python 3.12 and produces terminal and XML coverage reports. Coverage includes src and the CLI with an 85% minimum. Tests use temporary storage, mocked apply calls and actual Bash previews.

Console and UTF-8 logs record validation, simulation, Bash output and the summary. Rotation keeps three backups of approximately 1 MB each. Use --debug for field checks and diagnostic traces. Review logs before sharing. If startup fails, check write access to logs and configs. For a Bash path error, use Git Bash or run Python inside Linux. If nginx -t fails, review the reported configuration before restarting anything.
