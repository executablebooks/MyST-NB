"""Tests for filtering a notebook for download by removed cells."""

import nbformat

from myst_nb.core.config import NbParserConfig
from myst_nb.core.download import filter_notebook_for_download


def make_notebook():
    return nbformat.v4.new_notebook(
        cells=[
            nbformat.v4.new_markdown_cell("Some text"),
            nbformat.v4.new_code_cell(
                "x = 1",
                outputs=[nbformat.v4.new_output("stream", text="hello")],
            ),
            nbformat.v4.new_code_cell(
                "y = 2",
                outputs=[nbformat.v4.new_output("stream", text="world")],
                metadata={"tags": ["remove-input"]},
            ),
            nbformat.v4.new_code_cell(
                "z = 3",
                outputs=[nbformat.v4.new_output("stream", text="secret")],
                metadata={"tags": ["remove_output"]},
            ),
            nbformat.v4.new_code_cell(
                "setup = 'integration only'",
                outputs=[nbformat.v4.new_output("stream", text="setup ran")],
                metadata={"tags": ["remove-input", "remove-output"]},
            ),
            nbformat.v4.new_code_cell(
                "w = 4",
                outputs=[nbformat.v4.new_output("stream", text="cfg")],
                metadata={"mystnb": {"remove_code_source": True}},
            ),
        ]
    )


def sources_and_outputs(notebook):
    return [
        (cell.cell_type, cell.get("source", ""), cell.get("outputs", []))
        for cell in notebook.cells
    ]


def test_filter_notebook_for_download():
    notebook = make_notebook()
    filtered = filter_notebook_for_download(notebook, NbParserConfig())

    # markdown + 4 code cells remain; the fully removed cell is dropped
    assert [c.cell_type for c in filtered.cells] == [
        "markdown",
        "code",
        "code",
        "code",
        "code",
    ]
    code_cells = [c for c in filtered.cells if c.cell_type == "code"]

    # untagged cell is unchanged
    assert code_cells[0].source == "x = 1"
    assert code_cells[0].outputs[0].text == "hello"

    # remove-input clears the source but keeps outputs
    assert code_cells[1].source == []
    assert code_cells[1].outputs[0].text == "world"

    # remove-output clears outputs but keeps the source
    assert code_cells[2].source == "z = 3"
    assert code_cells[2].outputs == []

    # cell-level mystnb config (remove_code_source) also clears the source
    assert code_cells[3].source == []
    assert code_cells[3].outputs[0].text == "cfg"

    # the original notebook is not modified
    assert len(notebook.cells) == 6
    assert notebook.cells[4].source.startswith("setup")


def test_filter_notebook_for_download_global_config():
    notebook = make_notebook()
    config = NbParserConfig(remove_code_source=True, remove_code_outputs=True)
    filtered = filter_notebook_for_download(notebook, config)

    # every code cell has both removed at global level, so only markdown stays
    assert [c.cell_type for c in filtered.cells] == ["markdown"]
