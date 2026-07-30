from __future__ import annotations

from pathlib import Path

import nbformat
from nbclient import NotebookClient


PROJECT_ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_PATH = (
    PROJECT_ROOT / "notebooks" / "01_calidad_y_priorizacion.ipynb"
)
EXECUTED_NOTEBOOK_PATH = (
    PROJECT_ROOT / "output" / "01_calidad_y_priorizacion.executed.ipynb"
)


def main() -> None:
    notebook = nbformat.read(NOTEBOOK_PATH, as_version=4)
    client = NotebookClient(
        notebook,
        timeout=240,
        kernel_name="python3",
        resources={"metadata": {"path": str(PROJECT_ROOT)}},
    )
    executed = client.execute()
    EXECUTED_NOTEBOOK_PATH.parent.mkdir(parents=True, exist_ok=True)
    nbformat.write(executed, EXECUTED_NOTEBOOK_PATH)
    print(EXECUTED_NOTEBOOK_PATH)


if __name__ == "__main__":
    main()
