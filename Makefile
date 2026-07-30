PYTHON ?= python3

.PHONY: download transform pipeline test notebook clean

download:
	PYTHONPATH=src $(PYTHON) -m retc_residuos_industriales.cli download

transform:
	PYTHONPATH=src $(PYTHON) -m retc_residuos_industriales.cli transform

pipeline:
	PYTHONPATH=src $(PYTHON) -m retc_residuos_industriales.cli pipeline

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v

notebook:
	PYTHONPATH=src $(PYTHON) scripts/execute_notebook.py

clean:
	PYTHONPATH=src $(PYTHON) -m retc_residuos_industriales.cli clean
