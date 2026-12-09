"""Выполнение машинного кода и сохранение памяти данных в XML."""

import argparse
from pathlib import Path
from xml.etree import ElementTree as etree

from .instruction import (
    ADDRESS_BITS,
    BITWISE_NOT,
    CONSTANT_BITS,
    LOAD_CONSTANT,
    LOAD_MEMORY,
    REGISTER_BITS,
    STORE_MEMORY,
)
from .machine_code import INSTRUCTION_BYTES, decode_instruction


REGISTER_COUNT = 1 << REGISTER_BITS
MEMORY_SIZE = 1 << ADDRESS_BITS
DATA_MASK = (1 << CONSTANT_BITS) - 1


def execute(instruction, registers, memory):
    """Выполнить одну инструкцию над регистрами и памятью данных."""
    opcode, b, c = instruction
    if opcode == LOAD_CONSTANT:
        registers[c] = b
    elif opcode == LOAD_MEMORY:
        registers[b] = memory[c]
    elif opcode == STORE_MEMORY:
        memory[b] = registers[c]
    elif opcode == BITWISE_NOT:
        memory[c] = (~registers[b]) & DATA_MASK
    else:
        raise ValueError(f"неизвестный код операции {opcode}")


def run_program(machine_code):
    """Пройти по памяти команд и вернуть итоговую память данных."""
    registers = [0] * REGISTER_COUNT
    memory = [0] * MEMORY_SIZE
    for offset in range(0, len(machine_code), INSTRUCTION_BYTES):
        chunk = machine_code[offset:offset + INSTRUCTION_BYTES]
        try:
            instruction = decode_instruction(chunk)
            execute(instruction, registers, memory)
        except ValueError as error:
            raise ValueError(f"смещение {offset} байт: {error}") from error
    return memory


def validate_range(start, end):
    """Проверить обе границы включительного диапазона адресов."""
    if not 0 <= start <= end < MEMORY_SIZE:
        raise ValueError(f"ожидалось 0 <= начало <= конец <= {MEMORY_SIZE - 1}")


def write_dump(memory, start, end, output):
    """Записать в XML все ячейки в заданном диапазоне."""
    validate_range(start, end)
    root = etree.Element("memory", start=str(start), end=str(end))
    for address in range(start, end + 1):
        cell = etree.SubElement(root, "cell", address=str(address))
        cell.text = str(memory[address])
    tree = etree.ElementTree(root)
    etree.indent(tree, space="  ")
    tree.write(output, encoding="utf-8", xml_declaration=True)


def main():
    """Выполнить входной двоичный файл и записать XML-дамп."""
    parser = argparse.ArgumentParser(description="Интерпретатор УВМ")
    parser.add_argument("binary", type=Path, help="входной файл .bin")
    parser.add_argument("dump", type=Path, help="выходной файл .xml")
    parser.add_argument(
        "--range", nargs=2, required=True, type=int, metavar=("START", "END"),
        help="начальный и конечный адреса в десятичной записи, включительно",
    )
    args = parser.parse_args()

    try:
        validate_range(*args.range)
        memory = run_program(args.binary.read_bytes())
        write_dump(memory, *args.range, args.dump)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
