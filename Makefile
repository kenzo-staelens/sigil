COMPOSE_FILE := compose-tests.yml
PROJECT      := $(notdir $(CURDIR))
PIP_VOLUME   := $(PROJECT)_pip-cache

ifeq ($(OS),Windows_NT)
PYTHON := python
else
PYTHON := python3
endif

.PHONY: test-matrix clean-cache

test-matrix:
	$(PYTHON) .dev/run_matrix.py $(COMPOSE_FILE)

clean-cache:
	docker volume rm $(PIP_VOLUME) || echo "volume $(PIP_VOLUME) not found, nothing to clean"
