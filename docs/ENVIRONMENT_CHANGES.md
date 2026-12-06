# Environment Changes Log

| Step | Tool / Action | Version / Result | Command Used | Notes |
|---|---|---|---|---|
| 1 | Python check | `Python 3.14.0` | `python --version` | Pre-installed |
| 2 | Git check | `git version 2.52.0.windows.1` | `git --version` | Pre-installed |
| 3 | Virtual environment | `.venv` | `python -m venv .venv` | Created in project root |
| 4 | Python packages | `harbor==0.25.0`, `pyyaml==6.0.4`, `anthropic==2.17.0`, `python-pptx==1.0.2`, `pytest==9.2.0` | `pip install "harbor==0.25.*" pyyaml anthropic python-pptx pytest` | Installed in `.venv` |
| 5 | Build backend | `flit_core==4.2.0` | `pip install flit_core` | Needed for `pip install --no-build-isolation -e repos/click` |
| 6 | Target repo clone | `pallets/click` tag `8.5.1` (`cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`) | `git clone --depth 50 https://github.com/pallets/click repos/click && git checkout 8.5.1` | Clean unmodified baseline |
| 7 | Docker Desktop & WSL2 | **NOT INSTALLED (Blocked: requires admin + reboot)** | `wsl --status`, `docker --version` | WSL2 is not enabled and Docker Desktop is not installed. Requires user admin approval + reboot to run `harbor run` container checks. |
| 8 | `gh` / `ffmpeg` via winget | Cancelled (MSI installer hung on UAC prompt) | `winget install --id GitHub.cli ...` | User can install `gh` and `ffmpeg` or run elevated if needed |
