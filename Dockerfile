# AI CCTV Person Detection - Streamlit app
FROM python:3.12-slim

WORKDIR /app

# Install system deps for OpenCV and yt-dlp (ffmpeg for some YouTube videos)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1-mesa-glx \
    libglib2.0-0 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY boilerplate.py .

# Listen on all interfaces so nginx can proxy
ENV STREAMLIT_SERVER_HEADLESS=true
EXPOSE 8501
CMD ["streamlit", "run", "boilerplate.py", "--server.address=0.0.0.0", "--server.port=8501"]
