# Debugging the Resume Screening App

This guide explains how to debug the project line-by-line using VS Code and the command line (cmd.exe). It includes a ready-to-use VS Code `launch.json` you can add to the workspace for one-click debugging of Streamlit and Python scripts.

**Quick start (recommended)**
- Open the project in VS Code: `File → Open Folder` → project root.
- Make sure the Python extension is installed and the correct interpreter (venv) is selected.
- Press F5 after selecting the `Streamlit: Run app.py` configuration in the Run view.

**What this file covers**
- VS Code `launch.json` usage for Streamlit and normal Python files.
- How to set breakpoints and step through code.
- Using `pdb` / `breakpoint()` from the command line.
- Streamlit-specific tips and common pitfalls.

1) Use the included `.vscode/launch.json`

- The recommended configuration is provided in `.vscode/launch.json`. It contains three configurations:
  - `Python: Current File` — run the file currently open.
  - `Streamlit: Run app.py` — runs Streamlit via `python -m streamlit run app.py` and follows subprocesses.
  - `Attach to Process` — attach the debugger to an existing Python process.

2) Setting breakpoints
- Click the left gutter next to the line number (or press F9) to toggle a breakpoint.
- For conditional breakpoints right-click → `Add Conditional Breakpoint`.
- Use Logpoints to print values without stopping the process.

3) Step controls when a breakpoint hits
- F10 (Step Over) — execute current line and stop on next line in the same function.
- F11 (Step Into) — step into called functions.
- Shift+F11 (Step Out) — finish current function and return to caller.
- F5 (Continue) — resume execution until next breakpoint.

4) Streamlit-specific notes
- Streamlit runs a watcher and can spawn child processes. The `Streamlit: Run app.py` configuration in `launch.json` sets `subProcess: true` so the debugger follows child processes and your breakpoints will hit.
- If breakpoints do not hit:
  - Make sure you launched via the debugger (not `streamlit run` in a separate terminal) or use `Attach to Process` to attach to the running Streamlit process.
  - If you prefer running Streamlit manually, start it in the `cmd` terminal and then attach the debugger.

5) Using `pdb` / command-line debugging
- Add `breakpoint()` or `import pdb; pdb.set_trace()` in your code to start pdb when running from a terminal.
- Run scripts with pdb directly: `python -m pdb src\main.py`.
- For Streamlit, run `streamlit run app.py` in a terminal and the terminal will drop into pdb when `breakpoint()` is hit.

6) Inspecting LLM prompts and responses
- Put breakpoints around calls in `src/llm_integration.py` to inspect prompt text and responses.
- Prefer masked logging for PII-sensitive values; use `logger.debug()` rather than print for production-like tracing.

7) Attaching to a process
- Use the `Attach to Process` config and pick the correct Python process. This is useful when Streamlit was launched externally.

8) Useful command examples (cmd.exe)
```
REM Run the app (Windows)
run_app.bat

REM Run streamlit directly
streamlit run app.py

REM Run a script with pdb
python -m pdb src\main.py

REM Run pytest and drop to pdb on failures (if tests exist)
pytest tests/ --pdb
```

9) Next steps
- If you want, add the `.vscode/launch.json` file from the repository to your workspace (it is present in the repo root). Open the Run panel and choose `Streamlit: Run app.py`, then press F5.
- If you prefer, I can also add a short `DEBUG_SHORTCUTS.md` with screenshots or tailor the `launch.json` to a different entrypoint.

10) LLM Provider: GROQ (temporary) / GROK (future)

- This project now supports selecting the LLM provider via the `LLM_PROVIDER` environment variable. By default `config/settings.py` sets `LLM_PROVIDER` to `GROQ` so you can use the GROQ service for development.
- Environment variables you may set in `cmd.exe` (temporary for current shell):

```
REM Use GROQ (default)
set LLM_PROVIDER=GROQ
set GROQ_API_KEY=<your_groq_api_key>
set GROQ_MODEL=groq-1
set GROQ_API_BASE=https://api.groq.ai/v1

REM Switch to GROK (when ready)
set LLM_PROVIDER=GROK
set GROK_API_KEY=<your_grok_api_key>
set GROK_MODEL=grok-2
set GROK_API_BASE=https://api.x.ai/v1
```

- Demo mode: `config/settings.py` contains `DEMO_MODE = True` by default. When demo mode is `True`, the LLM client returns deterministic mock responses without calling external services. To exercise the real provider, set `DEMO_MODE = False` in `config/settings.py` or create the client with `demo_mode=False`.

- Quick test (demo mode): run the test script added at `tools/test_llm_provider.py`:

```
python tools\test_llm_provider.py
```

This runs a couple of extraction calls using `create_llm_client(demo_mode=True)` and prints the parsed JSON results so you can verify wiring without API keys.

---

Generated debug guide for this repo.
