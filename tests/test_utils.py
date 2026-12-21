"""Tests for shared utilities."""

from nbformat.v4 import new_output
import pytest

from myst_nb.core.utils import coalesce_streams


def _merge(*texts: str) -> str:
    outputs = [new_output("stream", name="stdout", text=text) for text in texts]
    merged = coalesce_streams(outputs)
    assert len(merged) == 1
    return merged[0]["text"]


@pytest.mark.parametrize(
    "texts,expected",
    [
        # progress updates that start with a carriage return (e.g. tqdm)
        (("\rprogress 1", "\rprogress 2", "\n"), "progress 2\n"),
        # progress updates that end with a carriage return (print(..., end="\r"))
        (("progress 1\r", "progress 2\r", "progress 3\n"), "progress 3\n"),
        # a carriage return after a newline starts a new line, as in Jupyter
        (("line\n", "\rnext"), "line\nnext\n"),
        # chunks without line endings are still put on separate lines
        (("a", "b"), "a\nb\n"),
        (("a\n", "b\n"), "a\nb\n"),
    ],
)
def test_coalesce_streams_carriage_return(texts, expected):
    assert _merge(*texts) == expected
