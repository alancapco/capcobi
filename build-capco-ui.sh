#!/bin/bash
# Quick script to build Capco BI with your branding changes

echo "🏗️  Building Capco BI Docker image with your branding..."
echo "⏱️  This will take 5-10 minutes..."

cd /Volumes/Orico/code/capco/capcobi/wren-ui

# Build the image
docker build -t capco-bi-ui:latest .

# Update docker-compose to use custom image
cd /Volumes/Orico/code/capco/capcobi/docker
sed -i.bak 's|ghcr.io/canner/wren-ui:${WREN_UI_VERSION}|capco-bi-ui:latest|g' docker-compose.yaml

# Restart with the new image
docker compose down wren-ui
docker compose up -d wren-ui

echo "✅ Done! Refresh your browser at http://localhost:3000"
echo "🎨 You should now see Capco BI branding!"
