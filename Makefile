.PHONY: install run test lint clean

install:
	pip install -r requirements.txt

run:
	python3 -m model.decision_model
	python3 -m model.monte_carlo

test:
	python3 -m pytest model/tests/ -q

lint:
	ruff check model/

clean:
	rm -f outputs/*.png outputs/*.csv
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
