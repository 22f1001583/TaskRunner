FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
# ffmpeg is added for audio processing (pydub)
RUN apt-get update && apt-get install -y \
    wget \
    curl \
    unzip \
    git \
    ffmpeg \
    libglib2.0-0 \
    libnss3 \
    libnspr4 \
    libatk1.0-0 \
    libatk-bridge2.0-0 \
    libcups2 \
    libdrm2 \
    libdbus-1-3 \
    libxcb1 \
    libxkbcommon0 \
    libx11-6 \
    libxcomposite1 \
    libxdamage1 \
    libxext6 \
    libxfixes3 \
    libxrandr2 \
    libgbm1 \
    libpango-1.0-0 \
    libcairo2 \
    libasound2 \
    && rm -rf /var/lib/apt/lists/*

# Install uv
RUN pip install uv

# Set up a new user named "user" with user ID 1000
RUN useradd -m -u 1000 user

# Set environment variable for Playwright browsers to a global path
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
RUN mkdir -p $PLAYWRIGHT_BROWSERS_PATH

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN uv pip install --system --no-cache-dir -r requirements.txt

# Install Playwright browsers (as root) and ensure they are in the shared path
RUN playwright install chromium
RUN playwright install-deps

# Change ownership of the app directory and playwright directory to the new user
RUN chown -R user:user /app $PLAYWRIGHT_BROWSERS_PATH

# Switch to the "user" user
USER user

# Copy the application code
COPY --chown=user:user . .

# Expose port 7860 for Hugging Face Spaces
EXPOSE 7860

# Command to run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]