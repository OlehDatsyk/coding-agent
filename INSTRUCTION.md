# INSTRUCTION.md - Complete Beginner's Guide

This guide assumes you have **never** used Python, Visual Studio Code, Git, FastAPI, or the OpenAI API before. Follow every step in order - don't skip ahead. It should take about 20-30 minutes.

## Table of contents

1. [Installing Python](#1-installing-python)
2. [Installing Visual Studio Code](#2-installing-visual-studio-code)
3. [Installing Git (optional)](#3-installing-git-optional)
4. [Installing required VS Code extensions](#4-installing-required-vs-code-extensions)
5. [Opening the project](#5-opening-the-project)
6. [Creating a virtual environment](#6-creating-a-virtual-environment)
7. [Activating the virtual environment](#7-activating-the-virtual-environment)
8. [Installing dependencies](#8-installing-dependencies)
9. [Creating the .env file](#9-creating-the-env-file)
10. [Obtaining API keys](#10-obtaining-api-keys)
11. [Configuring environment variables](#11-configuring-environment-variables)
12. [Running the application](#12-running-the-application)
13. [Opening the web interface](#13-opening-the-web-interface)
14. [Testing every feature](#14-testing-every-feature)
15. [Running automated tests](#15-running-automated-tests)
16. [Updating dependencies](#16-updating-dependencies)
17. [Project architecture](#17-project-architecture)
18. [Folder structure](#18-folder-structure)
19. [Common errors](#19-common-errors)
20. [Troubleshooting](#20-troubleshooting)
21. [FAQ](#21-faq)
22. [Security best practices](#22-security-best-practices)
23. [Next learning steps](#23-next-learning-steps)

---

## 1. Installing Python

The app requires **Python 3.12 or newer**.

1. Go to [python.org/downloads](https://www.python.org/downloads/).
2. Click the big **Download Python** button.
3. Run the installer.
   - **Windows:** On the first screen, check the box **"Add python.exe to PATH"** before clicking Install Now. This step is easy to miss and causes most beginner errors.
   - **macOS:** Run the downloaded `.pkg` file and click through the installer.
4. Verify the install. Open a terminal (see box below) and run:

```bash
python --version
```

If that fails on Windows, try `py --version`. If that fails on macOS, try `python3 --version`.

Expected output:

```
Python 3.12.4
```

> **What's a terminal?**
> - **Windows:** Press the Start key, type `cmd`, press Enter. This opens Command Prompt.
> - **macOS:** Press `Cmd + Space`, type `Terminal`, press Enter.
> You'll also use a terminal built directly into VS Code later - no need to switch windows.

---

## 2. Installing Visual Studio Code

1. Go to [code.visualstudio.com](https://code.visualstudio.com/).
2. Click **Download**.
3. Run the installer and accept the defaults.
4. Launch VS Code once to confirm it opens.

---

## 3. Installing Git (optional)

Git lets you download (clone) the project from GitHub and track changes. It is **optional** - you can also just download the project as a ZIP file. If you plan to use GitHub, install it:

1. Go to [git-scm.com/downloads](https://git-scm.com/downloads).
2. Download and run the installer, accepting the defaults.
3. Verify:

```bash
git --version
```

Expected output: `git version 2.4x.x`

---

## 4. Installing required VS Code extensions

1. Open VS Code.
2. Click the **Extensions** icon in the left sidebar (four squares icon), or press `Ctrl+Shift+X` (`Cmd+Shift+X` on Mac).
3. Search for and install each of these:

| Extension | Publisher | Why you need it |
|---|---|---|
| Python | Microsoft | Python language support, run/debug |
| Pylance | Microsoft | Fast autocomplete and type checking |
| Ruff | Charlie Marsh | Linting/formatting (matches this repo's style) |

This project also has a `.vscode/extensions.json` file - when you open the project folder, VS Code will show a notification offering to install these automatically. Click **Install All** if you see it.

---

## 5. Opening the project

**If you downloaded a ZIP:** Extract it anywhere (e.g. your Desktop), then in VS Code go to **File -> Open Folder...** and select the extracted `coding-agent` folder.

**If you're using Git:**

```bash
git clone <the repository URL>
cd coding-agent
code .
```

`code .` opens the current folder in VS Code.

---

## 6. Creating a virtual environment

A **virtual environment** is an isolated folder that holds this project's Python packages, separate from the rest of your computer. This prevents version conflicts between projects.

Open a terminal **inside VS Code**: **Terminal -> New Terminal** (or `` Ctrl+` ``).

```bash
python -m venv .venv
```

This creates a `.venv` folder in your project (it will not be uploaded to GitHub - it's excluded by `.gitignore`).

> **Skip this step manually if you plan to use the startup scripts** (`Start App.bat` / `Start App (Mac).command`) - they do this automatically. Steps 6-8 are here so you understand what's happening under the hood, and for anyone running things manually.

---

## 7. Activating the virtual environment

Activating "switches" your terminal to use the isolated environment.

**Windows (Command Prompt):**
```bash
.venv\Scripts\activate
```

**Windows (PowerShell):**
```bash
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
source .venv/bin/activate
```

You'll know it worked when your terminal prompt shows `(.venv)` at the start of the line, like:

```
(.venv) C:\Users\you\coding-agent>
```

VS Code will also usually detect the `.venv` automatically and offer to select it as your Python interpreter - click **Yes**/**Select Interpreter** if prompted.

---

## 8. Installing dependencies

With the virtual environment active, run:

```bash
pip install -r requirements.txt
```

This downloads FastAPI, Uvicorn, the OpenAI SDK, Pydantic, and the testing tools. It usually takes under a minute.

Expected output ends with something like:

```
Successfully installed fastapi-0.115.6 openai-1.59.6 pydantic-2.10.4 ...
```

---

## 9. Creating the .env file

Environment variables keep secrets (like API keys) out of your source code. The project ships an example file, `.env.example`, listing every variable it understands.

Copy it to a real `.env` file:

**Windows:**
```bash
copy .env.example .env
```

**macOS / Linux:**
```bash
cp .env.example .env
```

`.env` is already excluded from Git via `.gitignore`, so your secrets will never be accidentally uploaded.

---

## 10. Obtaining API keys

This project calls OpenAI's API, which requires a paid or trial API key (separate from a ChatGPT subscription).

1. Go to [platform.openai.com](https://platform.openai.com/) and sign up or log in.
2. Go to **API keys** (or visit [platform.openai.com/api-keys](https://platform.openai.com/api-keys) directly).
3. Click **Create new secret key**.
4. Give it a name (e.g. `coding-agent-local`) and click **Create**.
5. **Copy the key immediately** - OpenAI only shows it once. It looks like `sk-proj-...`.
6. You may also need to add billing details under **Settings -> Billing** for API calls to succeed.

---

## 11. Configuring environment variables

Open the `.env` file you created in VS Code (click it in the file explorer on the left). Replace the placeholder key:

```env
OPENAI_API_KEY=sk-your-key-here
```

with your real key:

```env
OPENAI_API_KEY=sk-proj-abc123...
```

Save the file (`Ctrl+S` / `Cmd+S`). You can leave every other variable at its default for now - see the table in `README.md` if you want to customize the model or ports later.

---

## 12. Running the application

With your virtual environment activated (step 7) and dependencies installed (step 8), run:

```bash
uvicorn app.main:app --reload
```

Expected output:

```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
2026-07-17 10:00:00 | INFO     | app.main | Starting Coding Agent (env=development, model=gpt-4.1-mini)
```

**Or, even simpler:** just double-click `Start App.bat` (Windows) or `Start App (Mac).command` (macOS). These scripts do everything from steps 6-8 automatically and then launch the app for you - no terminal typing required after your `.env` key is set.

> **macOS note:** The first time you double-click `Start App (Mac).command`, macOS Gatekeeper may block it. Right-click the file, choose **Open**, then click **Open** again in the dialog. You only need to do this once.

Leave this terminal window/app open while you use Coding Agent - closing it stops the server.

---

## 13. Opening the web interface

Open your web browser and go to:

```
http://127.0.0.1:8000
```

You should see the **Coding Agent** dashboard with a sidebar (Dashboard, Editor, History, Prompt Library).

To see the interactive API documentation instead, visit:

```
http://127.0.0.1:8000/docs
```

---

## 14. Testing every feature

Walk through each area of the app once to confirm everything works.

### Dashboard
Go to the **Dashboard** tab. It should show `0` for all stats initially - that's expected on a fresh install.

### Editor - run each of the 7 actions
Go to the **Editor** tab and paste this sample Python code into the **Code** panel:

```python
def add(a,b):
  return a+b
```

For each action below, select it from the **Action** dropdown, keep the language as **Python**, and click **Run Agent**:

| Action | What to expect |
|---|---|
| Explain Code | A plain-language explanation of what `add` does |
| Review Code | Notes about missing type hints, missing docstring, etc. |
| Refactor Code | A cleaned-up version with type hints and a docstring |
| Generate Code | New code, based on whatever you type in Instructions |
| Debug Code | Analysis assuming there's a bug (try intentionally broken code) |
| Write Tests | A pytest test file for the `add` function |
| Generate Documentation | Markdown docs describing `add` |

After each run, check the **Agent Plan** and **Tool Calls** panels below the output - these show the agent's planning step and any local tools it used (e.g. code metrics, TODO scanning).

### History
Go to the **History** tab. You should see every run you just performed, most recent first. Click **Delete** on one entry to confirm deletion works.

### Prompt Library
Go to the **Prompt Library** tab. You'll see a few pre-loaded example prompts. Fill in the form at the top (title, action, language, template text) and click **Save Prompt** - it should appear in the list below. Click **Use** on any prompt to load it into the Editor's Instructions field.

---

## 15. Running automated tests

The project includes a Pytest test suite covering the tool functions, storage, and the health endpoint.

```bash
pytest -v
```

Expected output ends with something like:

```
tests/test_health.py::test_health_check_returns_ok PASSED
tests/test_services.py::test_history_service_records_and_lists_entries PASSED
tests/test_tool_service.py::test_analyze_code_metrics_counts_lines_and_functions PASSED
...
========================= 8 passed in 1.2s =========================
```

These tests don't call the real OpenAI API, so they run instantly and don't cost anything.

---

## 16. Updating dependencies

To check what's installed:

```bash
pip list
```

To update everything in `requirements.txt` to newer compatible versions (do this occasionally, and re-run tests afterward):

```bash
pip install --upgrade -r requirements.txt
```

To add a brand-new package, install it, then freeze the exact version into `requirements.txt`:

```bash
pip install some-new-package
pip freeze | findstr some-new-package   REM Windows
pip freeze | grep some-new-package      # macOS/Linux
```

Then manually add the printed line (e.g. `some-new-package==1.2.3`) to `requirements.txt`.

---

## 17. Project architecture

Coding Agent follows **Clean Architecture**: dependencies point inward, so business logic never depends on frameworks.

```
Request -> API layer (FastAPI routes) -> Service layer (business logic) -> Domain layer (plain models)
                                              .
                                     Infrastructure (OpenAI client, JSON storage)
```

- **`app/domain/`** - Plain Pydantic models and enums. No FastAPI, no OpenAI SDK imports here.
- **`app/services/`** - The actual agent logic: planning, memory, tool calling, and orchestration (`agent_service.py`), plus supporting services for history and prompts.
- **`app/infrastructure/`** - Concrete implementations the services depend on (file-based JSON storage).
- **`app/api/`** - FastAPI routes and request/response schemas. Thin - it only translates HTTP <-> domain objects.
- **`static/`** - The dashboard/editor/history/prompt-library web UI. Plain HTML/CSS/JS, no build step.

**Why this matters for you as a beginner:** if you want to change *what the agent does*, edit `app/services/agent_service.py` or `app/services/tool_service.py`. If you want to change *how it looks*, edit files in `static/`. If you want to change *how it's configured*, edit `app/core/config.py` and `.env`.

---

## 18. Folder structure

```
coding-agent/
├── app/
│   ├── main.py #FastAPI entrypoint
│   ├── core/ #Config, logging, exceptions
│   ├── domain/ #Entities & enums
│   ├── services/ #Business logic
│   ├── infrastructure/storage/ #JSON file persistence
│   └── api/ #Routes & schemas
├── static/ #Web dashboard (HTML/CSS/JS)
├── tests/ #Pytest suite
├── data/ #Runtime data (history/prompts/memory JSON files)
├── .vscode/ #Editor settings, extensions, debug config
├── .env.example #Template for your secrets
├── requirements.txt #Python dependencies
├── pyproject.toml #Tool configuration (pytest, ruff, mypy)
├── Start App.bat #Windows one-click launcher
├── Start App (Mac).command #MacOS one-click launcher
├── README.md #Project overview
└── INSTRUCTION.md #This file
```

---

## 19. Common errors

| Error message | Cause | Fix |
|---|---|---|
| `'python' is not recognized as an internal or external command` | Python isn't on your PATH | Reinstall Python and check "Add python.exe to PATH" |
| `ModuleNotFoundError: No module named 'fastapi'` | Dependencies not installed, or venv not activated | Run steps 7 then 8 again |
| `OPENAI_API_KEY is not set` | `.env` missing or key not filled in | Redo steps 9-11 |
| `401 Unauthorized` from OpenAI | Invalid or revoked API key | Generate a new key (step 10) |
| `429 Too Many Requests` | Rate limit or no billing set up | Check billing at platform.openai.com |
| `Address already in use` | Port 8000 is already taken | Run `uvicorn app.main:app --port 8001` and open that port instead |
| Browser shows "This site can't be reached" | Server isn't running | Make sure the terminal/startup script is still running |
| `python: command not found` (Mac) | Use `python3` instead | Try `python3 -m venv .venv` |

---

## 20. Troubleshooting

**The app starts but every action fails with a 502 error.**
Your OpenAI API key is likely missing, invalid, or out of billing credit. Check the sidebar's health indicator - "API key missing" means `.env` isn't configured correctly. Re-check step 11.

**VS Code doesn't seem to be using my virtual environment.**
Press `Ctrl+Shift+P` (`Cmd+Shift+P`), type "Python: Select Interpreter", and choose the one inside `.venv`.

**I edited a file and nothing changed when I refresh the browser.**
If you ran `uvicorn` with `--reload` (as instructed), backend changes auto-reload - check the terminal for errors. Frontend (`static/`) changes just need a browser refresh; try a hard refresh (`Ctrl+Shift+R` / `Cmd+Shift+R`) to bypass the cache.

**The startup script closes immediately on Windows.**
Right-click `Start App.bat` and choose **Run as administrator**, or open a terminal, `cd` into the project folder, and run `"Start App.bat"` manually to see the error text.

**pip install is very slow or times out.**
This is usually a network/firewall issue. Try again on a different network, or run `pip install -r requirements.txt --timeout 120`.

---

## 21. FAQ

**Q: Does this cost money?**
A: VS Code, Python, and this repository are free. The OpenAI API is pay-as-you-go - small test requests typically cost fractions of a cent with `gpt-4.1-mini`, but check current pricing at [openai.com/api/pricing](https://openai.com/api/pricing).

**Q: Can I use a different AI provider?**
A: Not without code changes - `app/services/openai_client.py` is the only file that talks to OpenAI directly. You could adapt it to another provider's SDK if you're comfortable editing Python.

**Q: Where is my data stored?**
A: Locally, as JSON files under `data/history`, `data/prompts`, and `data/memory`. Nothing is sent anywhere except your code/instructions, which go to OpenAI's API to generate a response.

**Q: Can multiple people use this at once?**
A: The included JSON file storage is designed for single-user local development. For a shared/production deployment, swap in a real database (see the design note in `README.md`).

**Q: How do I stop the server?**
A: Click into the terminal (or the script's window) and press `Ctrl+C`. Or just close the window.

**Q: Is my API key safe?**
A: It stays in your local `.env` file, which is excluded from Git via `.gitignore`. Never paste it into chat, screenshots, or commits.

---

## 22. Security best practices

- **Never commit `.env`.** It's already git-ignored, but double-check before pushing if you ever rename or move it.
- **Never share your API key** in issues, pull requests, screenshots, or chat messages. If you accidentally expose one, revoke it immediately at [platform.openai.com/api-keys](https://platform.openai.com/api-keys) and create a new one.
- **Set spending limits** on your OpenAI account (Settings -> Billing -> Usage limits) so a bug or runaway loop can't produce a large bill.
- **Don't paste secrets into the Editor.** The agent sends whatever code you submit to OpenAI's API - don't include real credentials, private keys, or customer data in test snippets.
- **Keep dependencies updated** (step 16) to pick up security patches in FastAPI, Uvicorn, and the OpenAI SDK.
- **Run behind authentication if you deploy this publicly.** As shipped, the API has no login system - it's meant for local/single-user use. Add an auth layer before exposing it to the internet.

---

## 23. Next learning steps

Once you're comfortable running the app, here's a suggested path to go deeper:

1. **Python basics** - [docs.python.org/3/tutorial](https://docs.python.org/3/tutorial/) if functions, type hints, or `async`/`await` feel unfamiliar.
2. **FastAPI tutorial** - [fastapi.tiangolo.com/tutorial](https://fastapi.tiangolo.com/tutorial/) to understand routes, dependency injection, and Pydantic models in depth.
3. **Pydantic v2 docs** - [docs.pydantic.dev](https://docs.pydantic.dev/latest/) to understand how the request/response validation in `app/api/schemas.py` works.
4. **OpenAI Responses API guide** - [platform.openai.com/docs](https://platform.openai.com/docs/) for function calling, streaming, and reasoning parameters used in `app/services/openai_client.py`.
5. **Try extending the agent:** add an eighth action (e.g. "Translate Code" between languages) by following the pattern in `app/domain/enums.py` -> `app/services/agent_service.py` -> `static/js/app.js`.
6. **Learn Git properly** - [git-scm.com/book](https://git-scm.com/book/en/v2) once you're ready to track your own changes and push to GitHub.

You now have a fully working, locally-run AI coding agent. Happy building!
