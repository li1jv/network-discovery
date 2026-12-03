.DEFAULT_GOAL := help

.PHONY: help install lint format format-check typecheck \
        test coverage security audit check fix clean demo

help:           ## Display available commands
	@awk 'BEGIN {FS = ":.*## "} /^[a-zA-Z_-]+:.*## / \
	{printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install:        ## Install project and development dependencies
	python -m pip install -e ".[dev]"

lint:           ## Check code quality
	ruff check .

format:         ## Format source code
	ruff format .

format-check:   ## Check formatting without modifying files
	ruff format --check .

typecheck:      ## Run static type checking
	mypy src

test:           ## Run all tests
	pytest

coverage:       ## Generate coverage report
	pytest --cov=src --cov-report=term-missing

security:       ## Run static security analysis
	bandit -r src

audit:          ## Check dependency vulnerabilities
	pip-audit

check: lint format-check typecheck test  ## Run quality checks

fix:            ## Automatically fix and format code
	ruff check . --fix
	ruff format .

demo:           ## Run demonstration scenario
	python examples/test_scenario.py

clean:          ## Remove generated files and caches
	find . -type d -name __pycache__ -not -path './.venv/*' -prune -exec rm -rf {} +
	rm -rf .pytest_cache .mypy_cache .ruff_cache
	rm -rf build dist htmlcov .coverage
	rm -rf src/*.egg-info

pre-commit: lint format-check typecheck

ci: pre-commit test #security audit ( not up there yet)
