import argparse
import json
import sys
from pathlib import Path

from lark.exceptions import UnexpectedInput

from parser import ConfigError, parse_config


def main() -> int:
    """Прочитать конфиг и записать результат в JSON."""
    cli = argparse.ArgumentParser(description="Преобразует конфиг в JSON")
    cli.add_argument("--input", type=Path, required=True, help="Входной конфиг")
    cli.add_argument("--output", type=Path, required=True, help="Выходной JSON")
    args = cli.parse_args()

    try:
        text = args.input.read_text(encoding="utf-8")
        data = parse_config(text)
        json_text = json.dumps(data, ensure_ascii=False, indent=2)
        args.output.write_text(json_text + "\n", encoding="utf-8")
    except UnexpectedInput as error:
        print(
            f"Ошибка синтаксиса в строке {error.line}, "
            f"столбец {error.column}",
            file=sys.stderr,
        )
        print(error.get_context(text), end="", file=sys.stderr)
        return 1
    except (ConfigError, OSError, UnicodeError) as error:
        print(error, file=sys.stderr)
        return 1

    return 0

if __name__ == "__main__":
    raise SystemExit(main())
