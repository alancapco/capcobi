#!/bin/bash
set -e

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                                                                ║"
echo "║            🚀 Capco BI - Agentic Mode Setup 🚀                ║"
echo "║                                                                ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Get the script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo -e "${BLUE}📂 Project root: ${PROJECT_ROOT}${NC}"
echo ""

# Step 1: Build UI Docker image
echo -e "${YELLOW}Step 1/4: Building UI Docker image...${NC}"
cd "$PROJECT_ROOT/wren-ui"
docker build -t capco-bi-ui:latest .
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ UI image built successfully${NC}"
else
    echo -e "${RED}❌ UI image build failed${NC}"
    exit 1
fi
echo ""

# Step 2: Check .env file
echo -e "${YELLOW}Step 2/4: Checking environment configuration...${NC}"
cd "$PROJECT_ROOT/docker"
if [ ! -f ".env" ]; then
    echo -e "${RED}❌ .env file not found in docker/ directory${NC}"
    echo "   Please copy .env.example to .env and configure it"
    exit 1
fi
echo -e "${GREEN}✅ .env file found${NC}"
echo ""

# Step 3: Stop existing containers
echo -e "${YELLOW}Step 3/4: Stopping any existing containers...${NC}"
docker-compose -f docker-compose-agentic.yaml down 2>/dev/null || true
echo -e "${GREEN}✅ Cleaned up existing containers${NC}"
echo ""

# Step 4: Start services
echo -e "${YELLOW}Step 4/4: Starting services...${NC}"
docker-compose -f docker-compose-agentic.yaml up -d

if [ $? -eq 0 ]; then
    echo ""
    echo -e "${GREEN}✅ All services started successfully!${NC}"
    echo ""
    echo "╔════════════════════════════════════════════════════════════════╗"
    echo "║                     🎉 Ready to Test! 🎉                      ║"
    echo "╚════════════════════════════════════════════════════════════════╝"
    echo ""
    echo -e "${BLUE}📍 Services:${NC}"
    echo "   • UI:         http://localhost:3000"
    echo "   • Chat:       http://localhost:3000/chat"
    echo "   • AI Service: http://localhost:5555"
    echo "   • API Docs:   http://localhost:5555/docs"
    echo ""
    echo -e "${BLUE}📊 Check status:${NC}"
    echo "   docker-compose -f docker-compose-agentic.yaml ps"
    echo ""
    echo -e "${BLUE}📋 View logs:${NC}"
    echo "   docker-compose -f docker-compose-agentic.yaml logs -f"
    echo ""
    echo -e "${BLUE}🔍 View UI logs:${NC}"
    echo "   docker-compose -f docker-compose-agentic.yaml logs -f wren-ui"
    echo ""
    echo -e "${BLUE}🔍 View AI Service logs:${NC}"
    echo "   docker-compose -f docker-compose-agentic.yaml logs -f wren-ai-service"
    echo ""
    echo -e "${BLUE}🛑 Stop services:${NC}"
    echo "   docker-compose -f docker-compose-agentic.yaml down"
    echo ""
    echo -e "${YELLOW}⏳ Waiting for services to be ready (this may take 30-60 seconds)...${NC}"
    echo ""

    # Wait for services
    sleep 10
    echo -e "${GREEN}Services should be starting up now!${NC}"
    echo -e "${GREEN}Visit http://localhost:3000/chat to test the agentic mode${NC}"
else
    echo -e "${RED}❌ Failed to start services${NC}"
    exit 1
fi
