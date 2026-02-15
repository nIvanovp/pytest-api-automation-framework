.PHONY: install test allure-report allure-open clean docker-build docker-test

install:
	pip install -e ".[dev]"

test:
	rm -rf allure-results
	pytest

allure-report: test
	allure generate allure-results -o allure-report --clean

allure-open:
	allure open allure-report

clean:
	rm -rf allure-results allure-report .pytest_cache __pycache__

docker-build:
	docker build -t home-test-api .

docker-test: docker-build
	docker run --rm -v "$$(pwd)/allure-results:/app/allure-results" home-test-api
