#!/bin/bash

echo "🚀 Deploying Smart Grid AI System..."

# Build and start containers
docker-compose down
docker-compose build --no-cache
docker-compose up -d

echo "✅ Deployment completed!"
echo "📊 Access your application at:"
echo "   - Frontend: http://localhost"
echo "   - Backend API: http://localhost/api/v1"
echo "   - Health check: http://localhost/health"

# Show logs
echo "📋 Showing logs..."
docker-compose logs -f