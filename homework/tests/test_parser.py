import pytest
from lark.exceptions import UnexpectedInput

from src.parser import ConfigError, parse_config


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("42", 42),
        ("+16", 16),
        ("-3", -3),
        ('@"Турнир; <# финал #>"', "Турнир; <# финал #>"),
        ('@""', ""),
        ("table([])", {}),
        (
            'table([_outer = table([limit = -2]), name = @"Турнир"])',
            {"_outer": {"limit": -2}, "name": "Турнир"},
        ),
        ("; раньше\n42 ; после", 42),
        ("<# первый\nкомментарий #> 42 <# второй #>", 42),
        ("0 -> limit table([value = .(limit).])", {"value": 0}),
        ('@"Финал" -> title .(title).', "Финал"),
        ("2 -> first .(first). -> second .(second).", 2),
        (
            "table([limit = 16]) -> defaults table([nested = .(defaults).])",
            {"nested": {"limit": 16}},
        ),
    ],
)
def test_parse_config(text, expected):
    assert parse_config(text) == expected


@pytest.mark.parametrize(
    "text",
    ["table([limit = 16]", "table([value1 = 1])", '<# без конца', '@"текст'],
)
def test_invalid_syntax(text):
    with pytest.raises(UnexpectedInput):
        parse_config(text)


def test_constants_are_local_to_config():
    expected_limit = 16
    text = f"{expected_limit} -> limit .(limit)."
    assert parse_config(text) == expected_limit

    with pytest.raises(ConfigError, match="Неизвестная константа 'limit'"):
        parse_config("table([value = .(limit).])")
