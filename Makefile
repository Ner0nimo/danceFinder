.PHONY: help install dev-install run test lint format check clean

help:
	@echo "Available targets:"
	@echo "  install      - Install production dependencies"
	@echo "  dev-install  - Install dev dependencies"
	@echo "  run          - Start the backend server"
	@echo "  test         - Run tests"
	@echo "  lint         - Run ruff check"
	@echo "  format       - Run ruff format"
	@echo "  check        - Run lint + format check + tests"
	@echo "  clean        - Remove build artifacts"

install:
	pip install -e .

dev-install:
	pip install -e ".[dev]"

run:
	uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000

test:
	pytest tests/ -v

lint:
	ruff check backend/ tests/

format:
	ruff format backend/ tests/

check:
	ruff check backend/ tests/
	ruff format --check backend/ tests/
	pytest tests/ -v

clean:
	rm -rf __pycache__/
	rm -rf .pytest_cache/
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
