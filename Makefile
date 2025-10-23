# AI Language Tutor - Simplified Makefile
# Essential development commands only

.PHONY: help install dev test lint format clean run build up down logs

# Default target
help: ## Show this help message
	@echo "AI Language Tutor - Essential Commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# Development setup
install: ## Install dependencies with UV
	uv sync --dev
	@echo "✅ Dependencies installed"

setup: ## Copy .env.example to .env
	cp .env.example .env
	@echo "✅ Environment file created. Please edit .env with your configuration"

# Code quality
lint: ## Run linting checks
	uv run black --check app/ tests/

format: ## Format code
	uv run black app/ tests/

# Testing
test: ## Run tests
	uv run pytest tests/test_main.py tests/test_config.py -v

# Development
run: ## Run the application locally
	uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Docker production
build: ## Build Docker image
	docker build -t ai-language-tutor .

up: ## Start services with docker-compose
	docker compose up -d

down: ## Stop services
	docker compose down

logs: ## Show logs
	docker compose logs -f

# Cleanup
clean: ## Clean up temporary files
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache/
	rm -rf htmlcov/
	rm -rf .coverage
