#!/bin/bash

# Stop any running containers with the same name
docker stop playlist-generator 2>/dev/null || true
docker rm playlist-generator 2>/dev/null || true

# Build the Docker image
echo "Building Docker image..."
docker build -t playlist-generator .

# Run the container with an interactive shell
echo "Starting container with interactive shell..."
docker run -it --name playlist-generator playlist-generator /bin/bash

# Note: Once inside the container, you can run commands like:
# python find_similar_songs.py "happy upbeat songs" 