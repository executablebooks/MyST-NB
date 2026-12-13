"""Filter a notebook for download, honouring removed inputs/outputs."""

import copy
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from nbformat.notebooknode import NotebookNode

    from myst_nb.core.config import NbParserConfig


def _cell_level_config(config: "NbParserConfig", field: str, metadata: Any) -> Any:
    return config.get_cell_level_config(field, metadata, lambda *args: None)


def filter_notebook_for_download(
    notebook: "NotebookNode", config: "NbParserConfig"
) -> "NotebookNode":
    """Return a copy of the notebook with removed cell parts excluded.

    Mirrors the rendering rules for code cells: a cell configured or tagged
    to remove both its input and its output is dropped entirely, a cell
    removing only its input has its source emptied, and a cell removing
    only its output has its outputs emptied. The input notebook is not
    modified.
    """
    filtered = copy.deepcopy(notebook)
    cells = []
    for cell in filtered.cells:
        if cell.cell_type != "code":
            cells.append(cell)
            continue
        metadata = cell.get("metadata", {}) or {}
        tags = metadata.get("tags", []) or []
        remove_input = (
            _cell_level_config(config, "remove_code_source", metadata)
            or "remove_input" in tags
            or "remove-input" in tags
        )
        remove_output = (
            _cell_level_config(config, "remove_code_outputs", metadata)
            or "remove_output" in tags
            or "remove-output" in tags
        )
        if remove_input and remove_output:
            continue
        if remove_input:
            cell["source"] = []
        if remove_output:
            cell["outputs"] = []
        cells.append(cell)
    filtered["cells"] = cells
    return filtered
