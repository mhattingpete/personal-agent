#!/bin/bash
# Setup Claude Code authentication in Docker container
#
# This script helps you authenticate Claude Code inside the Docker container
# so it can use the Agent SDK for email classification.

echo "🔐 Setting up Claude Code authentication in Docker container..."
echo ""
echo "This will open an interactive session in the container."
echo "Follow the prompts to authenticate with your Claude Code subscription."
echo ""

# Run setup-token inside the container
docker exec -it personal-agent-backend-1 claude setup-token

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Authentication setup complete!"
    echo ""
    echo "The auth token has been saved to ~/.claude/ which is mounted from your host machine."
    echo "This means the authentication will persist even if you rebuild the container."
    echo ""
    echo "You can now restart the backend to use the Agent SDK:"
    echo "  docker-compose restart backend"
else
    echo ""
    echo "❌ Authentication failed."
    echo ""
    echo "Alternative: Use the API classifier instead by setting in .env or web UI:"
    echo "  CLASSIFICATION_PROVIDER=api"
    echo "  ANTHROPIC_API_KEY=sk-ant-your-key-here"
fi
