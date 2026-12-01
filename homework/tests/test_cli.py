import json
import subprocess
import sys
from pathlib import Path

import pytest

MAIN = Path(__file__).resolve().parents[1] / "src" / "main.py"


def test_writes_json(tmp_path):
    source = tmp_path / "input.conf"
    output = tmp_path / "output.json"
    source.write_text('table([title = @"Финал"])', encoding="utf-8")

    result = subprocess.run(
        [sys.executable, MAIN, "--input", source, "--output", output],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stderr == ""
    json_text = output.read_text(encoding="utf-8")
    assert json.loads(json_text) == {"title": "Финал"}
    assert "Финал" in json_text


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("table([limit = 16]", "Ошибка синтаксиса в строке 1, столбец"),
        ("table([limit = .(missing).])", "Неизвестная константа 'missing'"),
        (None, "input.conf"),
    ],
)
def test_reports_error(tmp_path, text, message):
    source = tmp_path / "input.conf"
    output = tmp_path / "output.json"
    if text is not None:
        source.write_text(text, encoding="utf-8")
    output.write_text("{}", encoding="utf-8")

    result = subprocess.run(
        [sys.executable, MAIN, "--input", source, "--output", output],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 1
    assert message in result.stderr
    assert "Traceback" not in result.stderr
    assert output.read_text(encoding="utf-8") == "{}"
