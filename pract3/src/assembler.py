"""Разбор исходного текста и CLI ассемблера."""

import argparse
from pathlib import Path

from .instruction import COMMANDS, OPERAND_BITS, Instruction


def parse_number(text):
    """Прочитать десятичное число или шестнадцатеричное с префиксом 0x."""
    base = 16 if text.lower().startswith("0x") else 10
    return int(text, base)


def parse_operand(text, kind):
    """Проверить форму и разрядность операнда заданного типа."""
    if kind == "register":
        if not text.lower().startswith("r") or not text[1:].isdecimal():
            raise ValueError(f"ожидался регистр r0–r7, получено {text!r}")
        text = text[1:]
    elif kind == "address":
        if not (text.startswith("[") and text.endswith("]")):
            raise ValueError(f"ожидался адрес в скобках, получено {text!r}")
        text = text[1:-1].strip()

    try:
        value = parse_number(text)
    except ValueError as error:
        raise ValueError(f"некорректное число {text!r}") from error

    maximum = (1 << OPERAND_BITS[kind]) - 1
    if not 0 <= value <= maximum:
        raise ValueError(f"значение {value} вне диапазона 0–{maximum}")
    return value


def parse_instruction(line):
    """Разобрать строку «мнемоника приёмник, источник» в поля A, B и C."""
    name, *arguments = line.split(maxsplit=1)
    command = COMMANDS.get(name.lower())
    if command is None:
        raise ValueError(f"неизвестная команда {name!r}")

    operands = arguments[0].split(",") if arguments else []
    if len(operands) != 2:
        raise ValueError("ожидалось два операнда через запятую")

    destination, source = (operand.strip() for operand in operands)
    b, c = (destination, source) if command.destination_in_b else (
        source, destination
    )
    return Instruction(
        command.opcode,
        parse_operand(b, command.b_kind),
        parse_operand(c, command.c_kind),
    )


def parse_program(source):
    """Разобрать программу, пропуская пустые строки и комментарии."""
    instructions = []
    for number, raw_line in enumerate(source.splitlines(), start=1):
        line = raw_line.partition(";")[0].strip()
        if not line:
            continue
        try:
            instructions.append(parse_instruction(line))
        except ValueError as error:
            raise ValueError(f"строка {number}: {error}") from error
    return instructions


def main():
    """Прочитать исходный файл и показать поля в тестовом режиме."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ, вариант 21")
    parser.add_argument("source", type=Path, help="исходный файл .asm")
    parser.add_argument("output", type=Path, help="выходной двоичный файл")
    parser.add_argument("--test", action="store_true", help="показать поля")
    args = parser.parse_args()

    try:
        instructions = parse_program(args.source.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")

    if args.test:
        for opcode, b, c in instructions:
            print(f"A={opcode}, B={b}, C={c}")


if __name__ == "__main__":
    main()
