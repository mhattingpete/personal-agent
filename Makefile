.PHONY: help install dev build up down logs clean test lint format

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-15s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install: ## Install all dependencies
	@echo "📦 Installing backend dependencies..."
	uv pip install -e .
	@echo "📦 Installing frontend dependencies..."
	cd frontend && npm install

dev: ## Run backend and frontend in development mode with Docker Compose
	@echo "🚀 Starting development servers with Docker Compose..."
	docker-compose -f docker-compose.dev.yml up

dev-build: ## Build and run development mode
	@echo "🚀 Building and starting development servers..."
	docker-compose -f docker-compose.dev.yml up --build

build: ## Build Docker images
	docker-compose build

up: ## Start all services with Docker Compose (production mode)
	docker-compose up -d

up-dev: ## Alias for 'make dev' - start development mode
	@make dev

down: ## Stop all services
	docker-compose down
	docker-compose -f docker-compose.dev.yml down 2>/dev/null || true

logs: ## View logs from all services (use COMPOSE_FILE env var or defaults to dev)
	@if [ -n "$$COMPOSE_FILE" ]; then \
		docker-compose logs -f; \
	else \
		docker-compose -f docker-compose.dev.yml logs -f; \
	fi

logs-backend: ## View backend logs only
	docker-compose -f docker-compose.dev.yml logs -f backend

logs-frontend: ## View frontend logs only
	docker-compose -f docker-compose.dev.yml logs -f frontend

logs-prod: ## View production logs
	docker-compose logs -f

restart: down up ## Restart all services

clean: ## Clean build artifacts and caches
	@echo "🧹 Cleaning up..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf backend/app/__pycache__
	rm -rf frontend/.next
	rm -rf frontend/node_modules
	rm -rf dist build *.egg-info

test: ## Run tests
	pytest

lint: ## Run linters
	@echo "🔍 Linting backend..."
	cd backend && ruff check .
	@echo "🔍 Linting frontend..."
	cd frontend && npm run lint

format: ## Format code
	@echo "✨ Formatting backend..."
	black backend/
	@echo "✨ Formatting frontend..."
	cd frontend && npx prettier --write .

setup: ## First-time setup
	@echo "🎯 Setting up Personal Agent..."
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "✅ Created .env file - IMPORTANT: Configure your Microsoft OAuth credentials!"; \
		echo "   See README.md for setup instructions"; \
	else \
		echo "⚠️  .env already exists"; \
	fi
	@make install
	@echo "✅ Setup complete!"
	@echo ""
	@echo "Next steps:"
	@echo "1. Configure Microsoft OAuth in .env file"
	@echo "2. Run 'make dev' (local) or 'make up' (Docker)"
