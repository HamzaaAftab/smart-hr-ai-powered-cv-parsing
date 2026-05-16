# ============================================
# Smart HR Backend - Hugging Face Spaces Docker
# ============================================
FROM python:3.11-slim

# System dependencies for building Python packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# HuggingFace Spaces runs containers as user ID 1000
RUN useradd -m -u 1000 user
USER user

ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH

# Set writable temp/cache dirs (HF only allows /tmp for writes)
ENV TMPDIR=/tmp \
    TEMP=/tmp \
    TMP=/tmp

WORKDIR $HOME/app

# Install Python dependencies first (Docker layer caching)
COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application code (sensitive files excluded via .dockerignore)
COPY --chown=user . .

# HuggingFace Spaces default port
EXPOSE 7860

# Start FastAPI server
CMD ["python", "main.py"]
