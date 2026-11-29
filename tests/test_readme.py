"""The examples in the README and in the Spanish guide do what they say.

A block that is never run drifts from the code while the suite stays green.
This runs every Python block as printed, checks that every JSON block parses,
runs the data examples through the checks, and runs the sales-report example
as a user would.
"""

import contextlib
import io
import json
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[1]
README = _ROOT / "README.md"
GUIDE = _ROOT / "docs" / "guia-rapida.md"
DOCS = [README, GUIDE]


def _blocks(path: Path, language: str) -> list[str]:
    return re.findall(rf"```{language}\n(.*?)```", path.read_text(encoding="utf-8"), re.DOTALL)


def _block(path: Path, marker: str) -> str:
    """The one Python block of `path` that holds `marker`."""
    found = [block for block in _blocks(path, "python") if marker in block]
    assert len(found) == 1, f"expected one Python block with {marker!r} in {path.name}"
    return found[0]


def _promised(block: str) -> list[str]:
    """What the block says it prints: the comment under each print()."""
    lines = block.splitlines()
    return [following[2:] for line, following in zip(lines, lines[1:]) if line.startswith("print(") and following.startswith("# ")]


def _printed(*blocks: str) -> list[str]:
    out = io.StringIO()
    namespace: dict[str, object] = {}
    sys.path.insert(0, str(_ROOT))
    try:
        with contextlib.redirect_stdout(out):
            for block in blocks:
                exec(block, namespace)
    finally:
        sys.path.remove(str(_ROOT))
    return out.getvalue().splitlines()


@pytest.mark.parametrize(("path", "marker"), [(README, "compose(draft"), (GUIDE, "compose(borrador")])
def test_the_quick_start_prints_what_its_comments_say(path: Path, marker: str) -> None:
    block = _block(path, marker)

    assert _promised(block), "the example no longer says what it prints"
    assert _printed(block) == _promised(block)


@pytest.mark.parametrize(
    ("path", "table", "database"),
    [(README, ("sales", "month", "units"), "sales.db"), (GUIDE, ("ventas", "mes", "unidades"), "ventas.db")],
)
def test_the_database_example_prints_what_its_comments_say(
    path: Path, table: tuple[str, str, str], database: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The database the example opens, made here with the months it reads and one it skips."""
    name, month_column, value_column = table
    db = sqlite3.connect(tmp_path / database)
    db.execute(f"CREATE TABLE {name} ({month_column} TEXT, {value_column} INTEGER)")
    db.executemany(f"INSERT INTO {name} VALUES (?, ?)", [("2026-08", 1100), ("2026-09", 1240), ("2026-10", 1440)])
    db.commit()
    db.close()
    monkeypatch.chdir(tmp_path)
    block = _block(path, "sqlite3.connect")

    assert _promised(block)
    assert _printed(block) == _promised(block)


@pytest.mark.parametrize(("path", "text", "out"), [
    (
        README,
        "In October sales rose 20% to 1,500 units. We added 37 new customers.",
        "Sales were 1,440 units (+16.1%). We added 37 new customers.",
    ),
    (
        GUIDE,
        "En octubre las ventas subieron un 20 % hasta 1.500 unidades. Sumamos 37 clientes nuevos.",
        "Las ventas fueron 1.440 unidades (+16,1 %). Sumamos 37 clientes nuevos.",
    ),
])
def test_the_data_file_example_decides_what_the_text_says(path: Path, text: str, out: str) -> None:
    sys.path.insert(0, str(_ROOT))
    try:
        from antihallucination import verify
        from antihallucination.data import parse_data
    finally:
        sys.path.remove(str(_ROOT))
    [raw] = [block for block in _blocks(path, "json") if '"facts"' in block]
    data = parse_data(json.loads(raw))
    doc = " ".join(path.read_text(encoding="utf-8").split())

    result = verify(text, data.facts, data.labels, data.sources, fallbacks=data.fallbacks, locale=data.locale or "en")

    assert [decision.action for decision in result.decisions] == ["replaced", "kept"]
    assert result.text == out
    # The page quotes the text and the sentence that replaces its first one.
    assert text in doc
    assert out.split(". ")[0] in doc


@pytest.mark.parametrize("path", DOCS, ids=lambda path: path.name)
def test_every_json_block_parses_and_the_server_command_is_the_registrys(path: Path) -> None:
    blocks = [json.loads(block) for block in _blocks(path, "json")]
    servers = [block["mcpServers"]["anti-hallucination"] for block in blocks if "mcpServers" in block]
    registry = json.loads((_ROOT / "server.json").read_text(encoding="utf-8"))["packages"][0]

    assert servers == [{"command": "uvx", "args": ["--with", "antihallucination[mcp]", "antihallucination", "mcp"]}]
    # The same launch as the registry's entry, without its version pins.
    assert [argument["value"].split("==")[0] for argument in registry["runtimeArguments"]] == ["antihallucination[mcp]"]
    assert [argument["value"] for argument in registry["packageArguments"]] == ["mcp"]


def test_the_sales_report_example_runs_and_its_receipt_replays() -> None:
    result = subprocess.run(
        [sys.executable, str(_ROOT / "examples" / "sales_report.py")],
        capture_output=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "Las ventas fueron 1.250 unidades (-3,2 %)." in result.stdout
    assert "replay:          reproduced" in result.stdout


def test_the_readme_write_example_runs_as_written(monkeypatch: pytest.MonkeyPatch) -> None:
    """No key here, so ClaudeWriter is swapped for a stand-in; every other name
    in the block is the real one, so a renamed function or argument fails."""
    sys.path.insert(0, str(_ROOT))
    try:
        import antihallucination.writers as writers
    finally:
        sys.path.remove(str(_ROOT))

    class StandIn:
        name = "test:stand-in"

        def __call__(self, system: str, prompt: str) -> str:
            assert "1,250" not in prompt and "-3.2" not in prompt
            return "Sales fell {sales_change:abs} to {sales}."

    monkeypatch.setattr(writers, "ClaudeWriter", StandIn)

    printed = _printed(_block(README, "compose(draft"), _block(README, "ClaudeWriter()"))

    assert printed[-1] == "Sales fell 3.2% to 1,250 units."
