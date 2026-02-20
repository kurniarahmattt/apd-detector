# AI CCTV: Real-time Person Detection (Phase 1)

Proof-of-concept (PoC) Computer Vision application for **person detection** on video input. Built with Streamlit, YOLO26, and OpenCV. Supports **file upload** and **YouTube URL**; Phase 1 focuses on detecting the **person** class (COCO class ID 0) with blue bounding boxes.

---

## Requirements

### Python version (mandatory)

**Python 3.10 or above is required.** Python 3.12 is recommended.

- Streamlit and several dependencies drop support for Python 3.9 and below; the app is developed and tested on **3.12**.
- To check your version: `python --version` or `python3 --version`.
- To install a specific version, use [pyenv](https://github.com/pyenv/pyenv) (recommended) or your system package manager (e.g. Homebrew on macOS). See [Setup](#setup) below.

### Other requirements

- **ffmpeg** (optional): needed for some YouTube videos when audio and video are separate streams. Install with `brew install ffmpeg` (macOS) or your system package manager.
- **Playwright** (for E2E tests only): browser binaries are installed via `playwright install` after installing Python dependencies.

---

## Project overview

| Item | Description |
|------|-------------|
| **App entrypoint** | `boilerplate.py` (Streamlit) |
| **Model** | YOLO26 nano (`yolo26n.pt`) via Ultralytics; downloads automatically on first run |
| **Detection** | Phase 1: **person** only (COCO class 0), blue bounding boxes |
| **Inputs** | Uploaded video file (MP4/AVI/MOV) or YouTube URL (downloaded via yt-dlp, then processed) |
| **E2E tests** | `pytest test_app.py` with pytest-playwright |

---

## Setup

### 1. Clone or open the project

```bash
cd /path/to/apd-detector
```

### 2. Install Python 3.10+ (recommended: 3.12)

**Using pyenv (recommended):**

```bash
# Install pyenv (macOS with Homebrew)
brew install pyenv

# Add to your shell config (e.g. ~/.zshrc) and restart the terminal:
#   export PYENV_ROOT="$HOME/.pyenv"
#   [[ -d $PYENV_ROOT/bin ]] && export PATH="$PYENV_ROOT/bin:$PATH"
#   eval "$(pyenv init -)"

# Install and use Python 3.12 in this project
pyenv install 3.12
pyenv local 3.12
```

The project includes a `.python-version` file set to `3.12`; with pyenv, `python` in this directory will use 3.12.

**Using Homebrew (macOS):**

```bash
brew install python@3.12
export PATH="/opt/homebrew/opt/python@3.12/bin:$PATH"
```

**Windows:** install Python 3.10+ from [python.org](https://www.python.org/downloads/) or the Microsoft Store.

### 3. Create virtual environment and install dependencies

**Option A – script (if `python` or `python3.12` is available):**

```bash
./setup_venv_312.sh
```

This creates `.venv`, upgrades pip, and runs `pip install -r requirements.txt`.

**Option B – manual:**

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. (Optional) Install Playwright browsers for E2E tests

```bash
playwright install
# or only Chromium:
playwright install chromium
```

---

## Running the demo

1. **Activate the virtual environment** (if not already):

   ```bash
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   ```

2. **Start the Streamlit app:**

   ```bash
   streamlit run boilerplate.py
   ```

3. Open the URL shown in the terminal (usually **http://localhost:8501**).

4. In the app:
   - **Model:** leave or change the YOLO model path (default `yolo26n.pt`).
   - **Confidence:** adjust the confidence threshold.
   - **Video source:** choose **Sample video**, **Upload File**, or **YouTube URL**.
   - **Sample video:** uses a predefined demo video (see below). Run `python scripts/download_sample_video.py` once to download it to `sample_videos/sample.mp4`.
   - **Upload:** select a video file (MP4/AVI/MOV).
   - **YouTube:** paste a URL; the app will download the video with yt-dlp, then run detection. Processing runs in one pass; you see the final frame when done.

**Sample video (predefined demo):**

- The app can load a built-in sample from `sample_videos/sample.mp4`. To create it (one time), from the project root with your venv activated:
  ```bash
  python scripts/download_sample_video.py
  ```
  This downloads a YouTube demo into `sample_videos/sample.mp4`. That path is in `.gitignore` so the file is not committed.

**Notes:**

- Streamlit reloads the app when you save source files; there is no separate `--reload` flag.
- If YouTube returns **HTTP 403**, run `pip install -U yt-dlp` and try again. For some videos, ffmpeg or browser cookies may be needed (see EXECUTION.md).

---

## Docker deployment

You can run the app with **Docker** and expose it via **Nginx** (reverse proxy) and optionally **ngrok** (public URL).

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and [Docker Compose](https://docs.docker.com/compose/install/) installed.

### Run with Nginx (local or VPS)

App and Nginx only; access at **http://localhost** (or your server’s IP).

```bash
docker compose up -d --build
```

- **App** (Streamlit) runs inside the network; **Nginx** listens on port **80** and proxies to the app.
- Open **http://localhost** (or `http://<your-server-ip>` if on a VPS).

Stop:

```bash
docker compose down
```

### Run with Nginx + ngrok (public URL)

To get a public HTTPS URL without a domain:

1. Sign up at [ngrok](https://ngrok.com/) and copy your **Auth Token**.
2. Create a `.env` file in the project root (do not commit it):

   ```bash
   NGROK_AUTHTOKEN=your_ngrok_token_here
   ```

3. Start all services including ngrok:

   ```bash
   docker compose --profile with-ngrok up -d --build
   ```

4. Check the ngrok container logs for the public URL:

   ```bash
   docker compose logs ngrok
   ```

   Use the `https://...ngrok.io` (or similar) URL to open the app from the internet.

Stop:

```bash
docker compose --profile with-ngrok down
```

### Layout

| Service   | Role |
|----------|------|
| **app**  | Streamlit app (port 8501 inside Docker). |
| **nginx**| Reverse proxy; exposes port 80, proxies to `app:8501`, supports WebSocket. |
| **ngrok**| Optional; tunnels port 80 to a public URL (use profile `with-ngrok`). |

- **Dockerfile**: Python 3.12-slim, installs dependencies and runs `streamlit run boilerplate.py --server.address=0.0.0.0`.
- **nginx.conf**: Proxies `/` to the Streamlit container with WebSocket support.
- **docker-compose.yml**: Defines `app`, `nginx`, and (optional) `ngrok`; ngrok reads `NGROK_AUTHTOKEN` from `.env`.

---

## Technical details

### Application flow

1. **Page load:** Streamlit runs `boilerplate.py`, loads the YOLO model (cached with `@st.cache_resource`), and renders the sidebar (model path, confidence, video source).
2. **Video input:**
   - **Upload:** file is written to a temporary file; path is passed to OpenCV.
   - **YouTube:** yt-dlp downloads the video into a temp directory; the resulting file path is passed to OpenCV. OpenCV cannot open YouTube stream URLs directly.
3. **Inference:** `cv2.VideoCapture(video_path)` reads frames; each frame is run through the model with the chosen confidence threshold. Only detections with class ID `0` (person) are drawn (blue box + label). The last frame is shown in the main area when the loop finishes.
4. **Cleanup:** Temporary files (upload or YouTube download) are removed after processing.

### Main dependencies

| Package | Role |
|--------|------|
| **streamlit** | Web UI and app server |
| **opencv-python-headless** | Video I/O and drawing (no GUI) |
| **ultralytics** | YOLO26 model loading and inference |
| **yt-dlp** | YouTube download for URL input |
| **numpy** | Array handling (used by OpenCV/Ultralytics) |
| **pytest**, **pytest-playwright** | E2E tests (browser automation) |

### Running E2E tests

From the project root with the venv activated:

```bash
pytest test_app.py -v
```

Tests start a Streamlit server, open the app in a headless browser, and assert that the title and sidebar appear and that no exception traceback is shown. See `EXECUTION.md` for options (e.g. `--headed`, `--browser firefox`).

---

## File layout

```
apd-detector/
├── README.md           # This file
├── EXECUTION.md        # Step-by-step execution and troubleshooting
├── boilerplate.py      # Streamlit app (entrypoint)
├── requirements.txt    # Python dependencies
├── Dockerfile          # Docker image for the app
├── docker-compose.yml  # App + Nginx + optional ngrok
├── nginx.conf          # Nginx reverse proxy for Streamlit
├── .dockerignore       # Excluded from Docker build
├── setup_venv_312.sh   # Venv creation script (Python 3.12)
├── .python-version     # pyenv: use Python 3.12 in this dir
├── pytest.ini          # Pytest config and markers
├── conftest.py         # Pytest hooks
├── test_app.py         # E2E tests (pytest + Playwright)
├── sample_videos/      # Predefined sample (run scripts/download_sample_video.py)
└── scripts/
    └── download_sample_video.py   # Download sample from YouTube
```

---

## Summary

- **Python > 3.10 is required;** 3.12 is recommended and used in this project (see `.python-version`).
- **Local run:** Create a venv, install from `requirements.txt`, then run **`streamlit run boilerplate.py`**.
- **Docker:** Run **`docker compose up -d --build`** for app + Nginx on port 80; add **`--profile with-ngrok`** and set **`NGROK_AUTHTOKEN`** in `.env` for a public URL.
- For more step-by-step commands and troubleshooting (YouTube 403, ffmpeg, Playwright), see **EXECUTION.md**.
