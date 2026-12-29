.PHONY: help docs-check

help:
	@echo "  make docs-check  Verify documentation consistency"

docs-check:
	python3 scripts/check_docs.py
