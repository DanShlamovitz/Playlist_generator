.PHONY: build shell run clean terminal stop

# Default target
all: build

# Build the Docker image
build:
	docker build -t playlist-generator .

# Run interactive shell in a new container
shell:
	docker run -it --name playlist-generator playlist-generator /bin/bash

# Run the playlist generator with a query (usage: make run query="happy songs")
run:
	docker run -it playlist-generator python find_similar_songs.py "$(query)"

# Clean up containers and images
clean:
	docker stop playlist-generator 2>/dev/null || true
	docker rm playlist-generator 2>/dev/null || true
	docker rmi playlist-generator 2>/dev/null || true

# Build and access terminal (rebuilds if needed and gives terminal access)
terminal: clean
	@echo "Building container..."
	@docker build -t playlist-generator .
	@echo "Starting container with terminal access..."
	@docker run -it --rm --name playlist-generator playlist-generator /bin/bash

# Stop running containers
stop:
	@echo "Stopping playlist-generator container..."
	@docker stop playlist-generator 2>/dev/null || true

# Show help
help:
	@echo "Available targets:"
	@echo "  make build     - Build the Docker image"
	@echo "  make shell     - Start an interactive shell in the container"
	@echo "  make run query=\"your query\"     - Run the playlist generator with a query"
	@echo "  make stop      - Stop running containers"
	@echo "  make clean     - Remove containers and images"
	@echo "  make terminal  - Build (or rebuild) and access container terminal"
	@echo "  make help      - Show this help message"
	@echo ""
	@echo "To build and access the container terminal:"
	@echo "  1. Run 'make terminal'"
	@echo "  2. Inside the container, you can run:"
	@echo "     python find_similar_songs.py \"your query here\"" 