# Tailwind standalone CLI (no Node needed). Override for your machine, e.g.
#   make TAILWIND_PLATFORM=macos-arm64 tailwind-install
TAILWIND_VERSION ?= v4.3.5
TAILWIND_PLATFORM ?= $(shell uname -s | tr A-Z a-z | sed 's/darwin/macos/')-$(shell uname -m | sed 's/x86_64/x64/;s/aarch64/arm64/')
TAILWIND := ./bin/tailwindcss
CSS_ARGS := -i assets/input.css -o app/static/css/styles.css

.PHONY: dev run test css tailwind-install

## dev: Tailwind in watch mode + uvicorn with auto-reload (Ctrl+C stops both)
dev: $(TAILWIND)
	trap 'kill 0' EXIT; $(TAILWIND) $(CSS_ARGS) --watch=always & uv run uvicorn app.main:app --reload --port 8000

## run: production-style server (minified CSS, no reload)
run: css
	uv run uvicorn app.main:app --host 0.0.0.0 --port 8000

## test: run the test suite
test:
	uv run pytest

## css: build the minified stylesheet once
css: $(TAILWIND)
	$(TAILWIND) $(CSS_ARGS) --minify

$(TAILWIND):
	@$(MAKE) tailwind-install

## tailwind-install: download the Tailwind standalone CLI into ./bin
tailwind-install:
	mkdir -p bin
	curl -sSL -o $(TAILWIND) https://github.com/tailwindlabs/tailwindcss/releases/download/$(TAILWIND_VERSION)/tailwindcss-$(TAILWIND_PLATFORM)
	chmod +x $(TAILWIND)
