.PHONY: help install lint format test clean

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-14s %s\n", $$1, $$2}'

install: ## Install package and dev dependencies
	pip install -e ".[dev]"

lint: ## Run linter checks
	ruff check src tests

format: ## Format code
	ruff format src tests

test: ## Run test suite
	pytest

clean: ## Remove local caches
	rm -rf .pytest_cache .ruff_cache .mypy_cache
	find . -type d -name "__pycache__" -exec rm -rf {} +
