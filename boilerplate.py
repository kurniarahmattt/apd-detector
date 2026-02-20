import os
import logging
import warnings

# Suppress Streamlit deprecation noise (e.g. use_container_width).
warnings.filterwarnings("ignore", message=".*use_container_width.*")
warnings.filterwarnings("ignore", category=DeprecationWarning, module="streamlit")
for _logger in ("streamlit", "streamlit.runtime"):
    logging.getLogger(_logger).setLevel(logging.ERROR)

import streamlit as st
import cv2
import tempfile
import yt_dlp
from ultralytics import YOLO

# --- Page Configuration ---
st.set_page_config(page_title="AI CCTV: Real-time Person Detection (Phase 1)", layout="wide")
st.title("👷‍♂️ AI CCTV: Real-time Person Detection (Phase 1)")

# --- Sidebar Controls ---
st.sidebar.header("Model Configuration")
model_path = st.sidebar.text_input("YOLO Model Path:", "yolo26n.pt")
conf_threshold = st.sidebar.slider("Confidence Threshold", 0.0, 1.0, 0.5, 0.05)

st.sidebar.header("Video Input Options")
input_source = st.sidebar.radio(
    "Select Video Source:",
    ("Sample video", "Upload File", "YouTube URL"),
    help="Sample video: predefined demo (run scripts/download_sample_video.py first).",
)

uploaded_video = None
youtube_url = ""
# Path to optional predefined sample video (downloaded by scripts/download_sample_video.py)
SAMPLE_VIDEO_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_videos")
SAMPLE_VIDEO_PATH = os.path.join(SAMPLE_VIDEO_DIR, "sample.mp4")

if input_source == "Upload File":
    uploaded_video = st.sidebar.file_uploader("Upload CCTV Video", type=['mp4', 'avi', 'mov'])
elif input_source == "YouTube URL":
    youtube_url = st.sidebar.text_input("Enter YouTube URL:", "", placeholder="https://www.youtube.com/watch?v=...")

# --- Initialize Model ---
@st.cache_resource
def load_model(path: str):
    """Loads and caches the YOLO model."""
    return YOLO(path)

try:
    model = load_model(model_path)
except Exception as e:
    st.error(f"Failed to load model: {e}")
    st.stop()

# --- Main Layout ---
col1, col2 = st.columns([3, 1])
video_placeholder = col1.empty()

# --- Video Processing Setup ---
# OpenCV cannot open YouTube stream URLs directly; we must use a local file.
video_path = None
temp_video_path = None

if input_source == "Sample video":
    if os.path.isfile(SAMPLE_VIDEO_PATH):
        video_path = SAMPLE_VIDEO_PATH
        temp_video_path = None
    else:
        video_path = None
        st.sidebar.info(
            "Sample video not found. Run from project root: "
            "`python scripts/download_sample_video.py`"
        )
elif input_source == "Upload File" and uploaded_video is not None:
    tfile = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
    tfile.write(uploaded_video.read())
    tfile.close()
    video_path = tfile.name
    temp_video_path = tfile.name

elif input_source == "YouTube URL" and youtube_url:
    with st.spinner("Downloading video from YouTube..."):
        temp_dir = None
        try:
            temp_dir = tempfile.mkdtemp()
            # Use a fixed template so we know the output filename; yt-dlp may add format id etc. otherwise.
            out_template = os.path.join(temp_dir, "video.%(ext)s")
            # Work around YouTube HTTP 403: try different player clients and browser-like headers.
            def _make_opts(player_clients):
                return {
                    "format": "best[ext=mp4]/best[ext=webm]/best",
                    "outtmpl": out_template,
                    "quiet": True,
                    "noplaylist": True,
                    "no_warnings": True,
                    "merge_output_format": "mp4",
                    "postprocessor_args": ["-y"],
                    "extractor_args": {
                        "youtube": {
                            "player_client": player_clients,
                            "player_skip": ["configs"],
                        }
                    },
                    "http_headers": {
                        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
                        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                        "Accept-Language": "en-us,en;q=0.5",
                    },
                }

            last_error = None
            for client_list in (["android", "web"], ["ios", "web"], ["web"]):
                try:
                    with yt_dlp.YoutubeDL(_make_opts(client_list)) as ydl:
                        ydl.download([youtube_url])
                    last_error = None
                    break
                except Exception as e:
                    last_error = e
                    err_str = str(e).lower()
                    if "403" in err_str or "forbidden" in err_str:
                        continue
                    raise
            if last_error is not None:
                raise last_error
            # Find the downloaded file (yt-dlp may name it video.mp4, video.webm, etc.)
            downloaded = None
            for name in os.listdir(temp_dir):
                if name.startswith("video."):
                    path = os.path.join(temp_dir, name)
                    if os.path.isfile(path) and os.path.getsize(path) > 0:
                        downloaded = path
                        break
            if downloaded:
                video_path = downloaded
                temp_video_path = temp_dir  # Mark directory for cleanup (we will remove dir + contents)
            else:
                st.error("Downloaded file is empty or missing. The video may be unavailable or restricted.")
                if temp_dir and os.path.isdir(temp_dir):
                    for f in os.listdir(temp_dir):
                        try:
                            os.unlink(os.path.join(temp_dir, f))
                        except OSError:
                            pass
                    try:
                        os.rmdir(temp_dir)
                    except OSError:
                        pass
        except Exception as e:
            st.error(f"Failed to download YouTube video: {e}")
            if temp_dir and os.path.isdir(temp_dir):
                for f in os.listdir(temp_dir):
                    try:
                        os.unlink(os.path.join(temp_dir, f))
                    except OSError:
                        pass
                try:
                    os.rmdir(temp_dir)
                except OSError:
                    pass

# --- Inference Loop ---
if video_path:
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        st.error("Error: Could not open video source.")
    else:
        st.success("Video source opened. Starting real-time inference...")
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            results = model(frame, conf=conf_threshold, verbose=False)
            for r in results:
                boxes = r.boxes
                for box in boxes:
                    cls = int(box.cls[0])
                    if cls == 0:
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        conf = float(box.conf[0])
                        color = (255, 0, 0)
                        label = f"Person: {conf:.2f}"
                        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                        cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            video_placeholder.image(frame_rgb, channels="RGB", width="stretch")
        cap.release()
        if temp_video_path and os.path.exists(temp_video_path):
            try:
                if os.path.isfile(temp_video_path):
                    os.unlink(temp_video_path)
                elif os.path.isdir(temp_video_path):
                    for f in os.listdir(temp_video_path):
                        os.unlink(os.path.join(temp_video_path, f))
                    os.rmdir(temp_video_path)
            except OSError:
                pass
else:
    st.info("Please provide a valid video source to begin.")