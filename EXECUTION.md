# Execution Guide – AI CCTV Person Detection (Phase 1)

Run these steps **in order** in a terminal.

---

## 1. Use Python 3.12 and create virtual environment

This project requires **Python 3.10 or above** (recommended: **3.12**). We recommend **pyenv** to manage Python versions (no `sudo`, per-project version via `.python-version`).

**Install Python 3.12 with pyenv (recommended):**

```bash
# Install pyenv if you don't have it (macOS with Homebrew)
brew install pyenv
# Add to ~/.zshrc and restart terminal:
#   export PYENV_ROOT="$HOME/.pyenv"
#   [[ -d $PYENV_ROOT/bin ]] && export PATH="$PYENV_ROOT/bin:$PATH"
#   eval "$(pyenv init -)"

# Install Python 3.12 and use it in this project
cd /Users/kurniarahmat/ai/apd-detector
pyenv install 3.12
pyenv local 3.12   # writes to .python-version; "python" will be 3.12 in this folder
```

**Alternative (Homebrew):** `brew install python@3.12` then `export PATH="/opt/homebrew/opt/python@3.12/bin:$PATH"`.  
**Windows:** install from [python.org](https://www.python.org/downloads/) or use the Microsoft Store.

**Create venv and install dependencies:** from the project folder run:

```bash
./setup_venv_312.sh
```

This removes the old `.venv`, creates a new one with Python 3.12, and runs `pip install -r requirements.txt`. Then:

```bash
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
streamlit run boilerplate.py
```

**Manual venv (if you prefer):**

```bash
cd /Users/kurniarahmat/ai/apd-detector
python -m venv .venv   # with pyenv local 3.12, "python" is already 3.12
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

---

## 3. Install Playwright browsers (for E2E tests)

```bash
playwright install
```

This downloads Chromium, Firefox, and WebKit. To install only Chromium:

```bash
playwright install chromium
```

---

## 4. Run E2E tests

```bash
pytest test_app.py -v
```

Run in headed mode (browser window visible):

```bash
pytest test_app.py -v --headed
```

If Chromium crashes (e.g. SIGSEGV in CI or sandbox), use Firefox instead:

```bash
playwright install firefox
pytest test_app.py -v --browser firefox
```

Run only E2E tests and skip others (if you add more markers later):

```bash
pytest test_app.py -v -m e2e
```

---

## 5. Run the Streamlit app

```bash
streamlit run boilerplate.py
```

Then open the URL shown in the terminal (usually `http://localhost:8501`).

**Note:** Streamlit has no `--reload` option; it reloads the app automatically when you save source files. Use only the command above. Use Python 3.10+ (ideally 3.12) to avoid deprecation warnings.

For **YouTube URL** to work, yt-dlp is used to download the video.

- Some videos may require **ffmpeg** (for merging separate video/audio streams). Install with: `brew install ffmpeg` (macOS) or your system package manager.
- If you get **HTTP 403 Forbidden**, try: `pip install -U yt-dlp` (update to the latest yt-dlp). The app already tries several YouTube client backends (android, ios, web). If 403 persists, YouTube may be blocking your IP or requiring browser cookies; run yt-dlp from the command line with `--cookies-from-browser chrome` (or `firefox`) to test.

---

## Summary

| Step | Command |
|------|---------|
| Python | 3.10+ (recommended: 3.12, via **pyenv**: `pyenv install 3.12` then `pyenv local 3.12`) |
| Create venv | `./setup_venv_312.sh` or `python -m venv .venv` |
| Activate venv | `source .venv/bin/activate` |
| Install deps | `pip install -r requirements.txt` |
| Install browsers | `playwright install` |
| Run tests | `pytest test_app.py -v` |
| Run app | `streamlit run boilerplate.py` |
