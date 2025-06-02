# Use Python 3.11 slim as base image
FROM python:3.11.7-slim

# Set working directory
WORKDIR /app

# Install system dependencies required for some Python packages
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    software-properties-common \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy only requirements to leverage Docker cache
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Create necessary directories (will work even with mounted volume)
RUN mkdir -p data/processed data/raw

# Set environment variables
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

# Set Azure OpenAI configuration
ENV AZURE_OPENAI_API_KEY=REMOVED
ENV AZURE_OPENAI_ENDPOINT=https://felpa-maee2ywn-eastus2.cognitiveservices.azure.com
ENV AZURE_OPENAI_API_VERSION=2025-01-01-preview
ENV AZURE_OPENAI_DEPLOYMENT=gpt-4o-mini
ENV AZURE_OPENAI_MODEL=gpt-4o-mini

# Default command (can be overridden)
CMD ["bash"]