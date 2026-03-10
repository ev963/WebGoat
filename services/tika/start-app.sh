
#!/bin/bash

echo "Starting Tika Vulnerability Project..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "Error: Docker is not running. Please start Docker first."
    exit 1
fi

# Stop any existing container
echo "Stopping any existing containers..."
docker compose down 2>/dev/null || true

# Start the container
echo "Starting container with port mapping to localhost:4000..."
docker compose up -d

# Wait a moment for startup
sleep 5

# Check if container is running
if docker ps | grep -q "tika-vuln-project"; then
    echo
    echo "✅ Container started successfully!"
    echo "📍 Application available at: http://localhost:4000"
    echo "🧪 Test version endpoint: http://localhost:4000/api/version"
    echo
    echo "To view logs: docker compose logs -f"
    echo "To stop: docker compose down"
    
    # Test if the service is responding
    echo "Testing service..."
    sleep 10
    if curl -s http://localhost:4000/api/version > /dev/null; then
        echo "✅ Service is responding!"
    else
        echo "⚠️  Service might still be starting up. Try again in a few seconds."
    fi
else
    echo "❌ Failed to start container. Check logs with: docker compose logs"
    exit 1
fi
