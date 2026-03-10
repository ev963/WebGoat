#!/bin/bash

echo "Building Docker image for Tika Vulnerability Project..."

docker build -t tika-vuln-project:latest .

if [ $? -eq 0 ]; then
    echo
    echo "Build successful!"
    echo
    echo "To run the container:"
    echo "  docker run -p 4000:4000 tika-vuln-project:latest"
    echo
    echo "Or use docker compose:"
    echo "  docker compose up"
    echo
    echo "To save image for sharing:"
    echo "  docker save tika-vuln-project:latest -o tika-vuln-project.tar"
    echo
    echo "To load image on another machine:"
    echo "  docker load -i tika-vuln-project.tar"
else
    echo "Build failed! Check the error messages above."
    exit 1
fi
