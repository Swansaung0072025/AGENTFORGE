#!/bin/bash
# AGENTFORGE Deployment Script
# Deploys AGENTFORGE to Netlify and/or Cloudflare Pages
# 
# Prerequisites:
#   - netlify CLI: npm install -g netlify-cli
#   - wrangler CLI: npm install -g wrangler
#   - Accounts on Netlify and Cloudflare
#
# Usage:
#   ./deploy.sh netlify    # Deploy to Netlify
#   ./deploy.sh cloudflare # Deploy to Cloudflare Pages
#   ./deploy.sh both       # Deploy to both
#   ./deploy.sh local      # Deploy locally with Docker

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FRONTEND_DIR="$PROJECT_DIR/agentforge/frontend"
BACKEND_DIR="$PROJECT_DIR/agentforge/backend"

echo "========================================"
echo "AGENTFORGE Deployment Script"
echo "========================================"
echo ""

# Check if we're in the right directory
if [ ! -f "$PROJECT_DIR/agentforge/backend/app.py" ]; then
    echo "ERROR: Must run from the agentforge project directory"
    echo "Current directory: $(pwd)"
    echo "Expected: $PROJECT_DIR"
    exit 1
fi

# Check if required tools are installed
check_tool() {
    if ! command -v "$1" &> /dev/null; then
        echo "WARNING: $1 is not installed"
        echo "  Install: $2"
        return 1
    fi
    return 0
}

echo "Checking prerequisites..."
check_tool "node" "https://nodejs.org/"
check_tool "npm" "https://nodejs.org/"
check_tool "netlify" "npm install -g netlify-cli"
check_tool "wrangler" "npm install -g wrangler"
echo ""

# Function to deploy to Netlify
deploy_netlify() {
    echo "========================================"
    echo "Deploying to Netlify..."
    echo "========================================"
    
    if ! command -v netlify &> /dev/null; then
        echo "ERROR: netlify CLI not installed. Run: npm install -g netlify-cli"
        return 1
    fi
    
    cd "$FRONTEND_DIR"
    
    # Initialize Netlify site if not already initialized
    if [ ! -f .netlify/state.json ]; then
        echo "Initializing Netlify site..."
        netlify init --manual || true
    fi
    
    # Deploy
    echo "Deploying to Netlify..."
    netlify deploy --prod --dir=. || {
        echo "ERROR: Netlify deployment failed"
        return 1
    }
    
    echo "✓ Netlify deployment complete!"
    cd "$PROJECT_DIR"
}

# Function to deploy to Cloudflare Pages
deploy_cloudflare() {
    echo "========================================"
    echo "Deploying to Cloudflare Pages..."
    echo "========================================"
    
    if ! command -v wrangler &> /dev/null; then
        echo "ERROR: wrangler CLI not installed. Run: npm install -g wrangler"
        return 1
    fi
    
    cd "$FRONTEND_DIR"
    
    # Login if not already logged in
    if ! wrangler whoami &> /dev/null; then
        echo "Logging into Cloudflare..."
        wrangler login || {
            echo "ERROR: Cloudflare login failed"
            return 1
        }
    fi
    
    # Deploy
    echo "Deploying to Cloudflare Pages..."
    wrangler pages deploy . --project-name=agentforge || {
        echo "ERROR: Cloudflare deployment failed"
        return 1
    }
    
    echo "✓ Cloudflare deployment complete!"
    cd "$PROJECT_DIR"
}

# Function to deploy locally with Docker
deploy_local() {
    echo "========================================"
    echo "Deploying locally with Docker..."
    echo "========================================"
    
    if ! command -v docker &> /dev/null; then
        echo "ERROR: Docker is not installed"
        return 1
    fi
    
    if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
        echo "ERROR: Docker Compose is not installed"
        return 1
    fi
    
    cd "$PROJECT_DIR"
    
    # Stop existing container if running
    docker-compose down 2>/dev/null || true
    
    # Build and start
    echo "Building and starting AGENTFORGE..."
    docker-compose up -d --build
    
    echo "✓ Local deployment complete!"
    echo "   Application: http://localhost:5000"
    echo "   API: http://localhost:5000/api/health"
    cd "$PROJECT_DIR"
}

# Main deployment logic
case "${1:-help}" in
    netlify)
        deploy_netlify
        ;;
    cloudflare)
        deploy_cloudflare
        ;;
    both)
        deploy_netlify
        deploy_cloudflare
        ;;
    local)
        deploy_local
        ;;
    *)
        echo "Usage: $0 {netlify|cloudflare|both|local}"
        echo ""
        echo "  netlify   - Deploy frontend to Netlify Pages"
        echo "  cloudflare - Deploy frontend to Cloudflare Pages"
        echo "  both      - Deploy to both Netlify and Cloudflare"
        echo "  local     - Deploy locally with Docker"
        echo ""
        echo "Note: You must configure your backend API URL separately."
        echo "      The frontend needs to know where your backend is hosted."
        echo ""
        echo "Prerequisites:"
        echo "  - Node.js and npm installed"
        echo "  - netlify-cli: npm install -g netlify-cli"
        echo "  - wrangler: npm install -g wrangler"
        echo "  - Docker (for local deployment)"
        echo ""
        exit 1
        ;;
esac

echo ""
echo "========================================"
echo "Deployment complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo "1. Deploy your Flask backend to a hosting provider (Railway, Render, Fly.io, etc.)"
echo "2. Update the frontend API_BASE_URL to point to your backend"
echo "3. Redeploy the frontend if needed"
echo "4. Share your application URL with users"
echo ""
echo "For detailed instructions, see DEPLOYMENT.md"