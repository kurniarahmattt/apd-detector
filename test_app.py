"""
End-to-End (E2E) tests for the Streamlit AI CCTV Person Detection app.

Uses pytest and Playwright to:
- Generate a 1-second dummy video with OpenCV
- Run Streamlit in headless mode
- Assert app title and absence of exception tracebacks
- Clean up dummy video and Streamlit process
"""

import os
import subprocess
import sys
import tempfile
import time

import cv2
import numpy as np
import pytest
from playwright.sync_api import Page


# Default port for Streamlit in E2E tests
STREAMLIT_PORT = "8501"
STREAMLIT_URL = f"http://localhost:{STREAMLIT_PORT}"
APP_TITLE_TEXT = "AI CCTV: Real-time Person Detection (Phase 1)"
# Substring that indicates an unhandled exception in Streamlit UI
TRACEBACK_INDICATOR = "Traceback (most recent call last)"


def _wait_for_streamlit_ready(url: str, timeout_seconds: float = 30.0) -> None:
    """Poll the Streamlit URL until the server responds or timeout."""
    import urllib.request
    import urllib.error

    start = time.time()
    last_error = None
    while time.time() - start < timeout_seconds:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "pytest-e2e"})
            with urllib.request.urlopen(req, timeout=2) as _:
                return
        except (OSError, urllib.error.URLError) as e:
            last_error = e
        time.sleep(0.3)
    raise AssertionError(f"Streamlit did not become ready at {url} within {timeout_seconds}s. Last error: {last_error}")


@pytest.fixture(scope="module")
def dummy_video_path():
    """
    Create a 1-second dummy video file using OpenCV and yield its path.
    The file is removed after the test module finishes.
    """
    fps = 30
    duration_sec = 1
    width, height = 640, 480
    fd, path = tempfile.mkstemp(suffix=".mp4")
    os.close(fd)
    try:
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        out = cv2.VideoWriter(path, fourcc, fps, (width, height))
        for _ in range(fps * duration_sec):
            frame = __make_dummy_frame(width, height)
            out.write(frame)
        out.release()
        yield path
    finally:
        if os.path.exists(path):
            os.unlink(path)


def __make_dummy_frame(width: int, height: int):
    """Generate a single BGR frame (gradient) for dummy video."""
    arr = np.zeros((height, width, 3), dtype=np.uint8)
    arr[:] = (120, 100, 80)  # BGR
    return arr


@pytest.fixture(scope="module")
def streamlit_server(dummy_video_path):
    """
    Start Streamlit running boilerplate.py in headless mode.
    Yields the base URL and ensures the process is terminated on teardown.
    """
    app_dir = os.path.dirname(os.path.abspath(__file__))
    app_file = os.path.join(app_dir, "boilerplate.py")
    env = os.environ.copy()
    env["STREAMLIT_SERVER_HEADLESS"] = "true"
    env["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"
    proc = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", app_file, "--server.port", STREAMLIT_PORT],
        cwd=app_dir,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        _wait_for_streamlit_ready(STREAMLIT_URL)
        yield STREAMLIT_URL
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)


@pytest.fixture
def app_url(streamlit_server):
    """Expose the Streamlit base URL to tests."""
    return streamlit_server


@pytest.mark.e2e
def test_app_title_present_and_no_traceback(page: Page, app_url: str) -> None:
    """
    E2E: Open the app, verify the main title is visible and no exception
    traceback is shown in the UI.
    """
    page.goto(app_url, wait_until="domcontentloaded", timeout=15000)
    page.wait_for_load_state("networkidle", timeout=10000)

    # Ensure main content is present
    page_content = page.content()

    # Assert the Phase 1 app title text is present (title or heading)
    assert APP_TITLE_TEXT in page_content, (
        f"Expected app title text '{APP_TITLE_TEXT}' not found in page content."
    )

    # Assert no Python traceback is visible (indicates unhandled exception)
    assert TRACEBACK_INDICATOR not in page_content, (
        "Page must not display an exception traceback (Traceback (most recent call last))."
    )


@pytest.mark.e2e
def test_app_sidebar_visible(page: Page, app_url: str) -> None:
    """E2E: Verify sidebar with video source options is present."""
    page.goto(app_url, wait_until="domcontentloaded", timeout=15000)
    page.wait_for_load_state("networkidle", timeout=10000)

    # Sidebar typically contains "Select Video Source" or "Model Configuration"
    sidebar = page.locator("[data-testid='stSidebar']").first
    sidebar.wait_for(state="visible", timeout=5000)
    text = sidebar.inner_text()
    assert "Video" in text or "Model" in text, "Sidebar should show video/model options."
