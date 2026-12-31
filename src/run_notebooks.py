"""Jalankan notebook dari atas ke bawah. python -m src.run_notebooks [nama ...]"""
import sys

import nbformat
from nbclient import NotebookClient

from src.config import ROOT

for f in [ROOT / "notebooks" / n for n in sys.argv[1:]] or sorted((ROOT / "notebooks").glob("*.ipynb")):
    nb = nbformat.read(f, as_version=4)
    NotebookClient(nb, timeout=300, resources={"metadata": {"path": str(ROOT)}}).execute()
    nbformat.write(nb, f)
    print("OK", f.name)
