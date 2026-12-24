.PHONY: setup check pipeline web bundle-validate test

setup:
	pip install -r pipeline/requirements.txt
	cd web && pnpm install

check:
	python -m ruff check pipeline/
	python -m pytest pipeline/tests
	python -m pipeline.bundle.validate_bundle

pipeline:
	python -m pipeline.run --clip $(or $(CLIP),sample-1)

bundle-validate:
	python -m pipeline.bundle.validate_bundle

web:
	cd web && pnpm dev

test: check
