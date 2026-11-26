
.PHONY: install lint format format-check typecheck test coverage check clean

install:
	uv sync --dev

lint:
	uv run ruff check .

format:
	uv run ruff check --fix .
	uv run ruff format .

format-check:
	uv run ruff format --check .

typecheck:
	uv run mypy src/newhere

test:
	uv run pytest

coverage:
	uv run pytest --cov=newhere --cov-report=term-missing

check: lint format-check typecheck test

clean:
	rm -rf .pytest_cache .mypy_cache .ruff_cache .coverage htmlcov
