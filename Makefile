.PHONY: help setup install run run-weather run-energy run-pipeline test lint format clean docs logs jupyter dbt-run dbt-test

# Variables
PYTHON := python3
PIP := pip3
VENV := venv
SHELL := /bin/bash

# Colors for output
CYAN := \033[0;36m
GREEN := \033[0;32m
YELLOW := \033[0;33m
NC := \033[0m # No Color

help:
	@echo "$(CYAN)Weather + Energy Consumption Pipeline$(NC)"
	@echo "$(CYAN)=====================================$(NC)"
	@echo ""
	@echo "Available commands:"
	@echo ""
	@echo "  $(GREEN)setup$(NC)              Create virtual environment and install dependencies"
	@echo "  $(GREEN)install$(NC)            Install dependencies"
	@echo "  $(GREEN)run$(NC)                Run complete pipeline (weather + energy + dbt)"
	@echo "  $(GREEN)run-weather$(NC)        Run weather ingestion only"
	@echo "  $(GREEN)run-energy$(NC)         Run energy generation only"
	@echo "  $(GREEN)run-pipeline$(NC)       Run main orchestration pipeline"
	@echo ""
	@echo "  $(GREEN)test$(NC)               Run tests (if available)"
	@echo "  $(GREEN)lint$(NC)               Lint Python code (flake8)"
	@echo "  $(GREEN)format$(NC)             Format code with Black"
	@echo "  $(GREEN)clean$(NC)              Clean up temporary files"
	@echo ""
	@echo "  $(GREEN)jupyter$(NC)            Start Jupyter notebook server"
	@echo "  $(GREEN)logs$(NC)               Show last 50 lines of pipeline log"
	@echo "  $(GREEN)logs-tail$(NC)          Tail pipeline log (follow mode)"
	@echo ""
	@echo "  $(GREEN)dbt-run$(NC)            Run dbt models"
	@echo "  $(GREEN)dbt-test$(NC)           Run dbt tests"
	@echo "  $(GREEN)dbt-docs$(NC)           Generate dbt documentation"
	@echo ""
	@echo "  $(GREEN)help$(NC)               Show this help message"

setup: venv install
	@echo "$(GREEN)✓ Setup complete!$(NC)"
	@echo "Activate virtual environment: source venv/bin/activate"

venv:
	@echo "Creating virtual environment..."
	$(PYTHON) -m venv $(VENV)
	@echo "$(GREEN)✓ Virtual environment created$(NC)"

install:
	@echo "Installing dependencies..."
	$(PIP) install -r requirements.txt
	@echo "$(GREEN)✓ Dependencies installed$(NC)"

run: run-pipeline
	@echo "$(GREEN)✓ Pipeline execution complete!$(NC)"

run-weather:
	@echo "Running weather ingestion..."
	@mkdir -p logs
	$(PYTHON) src/ingest_weather.py

run-energy:
	@echo "Running energy data generation..."
	@mkdir -p logs
	$(PYTHON) src/ingest_energy.py

run-pipeline:
	@echo "Running complete pipeline..."
	@mkdir -p logs data/{raw,processed}
	$(PYTHON) src/run_pipeline.py

test:
	@echo "Running tests..."
	pytest tests/ -v

lint:
	@echo "Running linting (flake8)..."
	flake8 src/ --count --select=E9,F63,F7,F82 --show-source --statistics
	flake8 src/ --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics

format:
	@echo "Formatting code with Black..."
	black src/ --line-length=127
	@echo "$(GREEN)✓ Code formatted$(NC)"

clean:
	@echo "Cleaning up temporary files..."
	find . -type f -name '*.pyc' -delete
	find . -type d -name '__pycache__' -delete
	find . -type d -name '.pytest_cache' -delete
	find . -type d -name '.mypy_cache' -delete
	rm -rf build/ dist/ *.egg-info/
	@echo "$(GREEN)✓ Cleanup complete$(NC)"

jupyter:
	@echo "Starting Jupyter notebook server..."
	jupyter notebook notebooks/

logs:
	@echo "Last 50 lines of pipeline log:"
	@tail -n 50 logs/pipeline.log 2>/dev/null || echo "No log file yet. Run 'make run-pipeline' first."

logs-tail:
	@echo "Following pipeline log (Ctrl+C to stop)..."
	@tail -f logs/pipeline.log 2>/dev/null || echo "No log file yet. Run 'make run-pipeline' first."

dbt-run:
	@echo "Running dbt models..."
	cd dbt && dbt run

dbt-test:
	@echo "Running dbt tests..."
	cd dbt && dbt test

dbt-docs:
	@echo "Generating dbt documentation..."
	cd dbt && dbt docs generate && dbt docs serve

# Development commands
dev-setup: setup
	$(PIP) install -e .
	@echo "$(GREEN)✓ Development environment setup complete$(NC)"

check-env:
	@echo "Checking environment..."
	@echo "Python: $$($(PYTHON) --version)"
	@echo "Pip: $$($(PIP) --version)"
	@echo ""
	@echo "Installed packages:"
	@$(PIP) list | head -20

show-structure:
	@echo "Project structure:"
	@tree -L 2 -I '__pycache__|*.egg-info' . 2>/dev/null || find . -maxdepth 2 -not -path '*/.*' -type f

# Quick test run (small dataset)
test-pipeline:
	@echo "Running pipeline with test data..."
	@mkdir -p logs data/{raw,processed}
	$(PYTHON) src/ingest_weather.py
	$(PYTHON) src/ingest_energy.py
	@echo "$(GREEN)✓ Test pipeline complete. Check data/processed/ for results.$(NC)"

# View analytics summary
show-analytics:
	@echo "Analytics Summary:"
	@echo "=================="
	@cat data/processed/analytics_summary.txt 2>/dev/null || echo "Run 'make run-pipeline' first"

# Install pre-commit hooks (optional)
install-hooks:
	@echo "Installing pre-commit hooks..."
	pre-commit install
	@echo "$(GREEN)✓ Pre-commit hooks installed$(NC)"
