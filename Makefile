.PHONY: help run test docker

help:
	@echo "Commands:"
	@echo "  run     - Run the demo app"
	@echo "  test    - Run tests via pytest"
	@echo "  docker  - Build & run Docker"

run:
	python3 app.py

test:
	pytest

docker:
	docker-compose up --build
