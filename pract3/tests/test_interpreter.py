"""Проверки исполнения программы и формата дампа."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as etree

from src.assembler import parse_program
from src.instruction import Instruction
from src.interpreter import MEMORY_SIZE, run_program, validate_range
from src.machine_code import decode_instruction, encode_program


PROJECT = Path(__file__).resolve().parents[1]
EXAMPLES = PROJECT / "examples"


def assemble_example(name):
    """Прочитать и ассемблировать демонстрационный исходник."""
    source = (EXAMPLES / name).read_text(encoding="utf-8")
    return encode_program(parse_program(source))


class InterpreterTests(unittest.TestCase):
    """Проверки декодирования, цикла исполнения и аргументов CLI."""

    def test_decodes_specification_bytes(self):
        self.assertEqual(
            decode_instruction(bytes.fromhex("98 B4 07")),
            Instruction(24, 2, 986),
        )

    def test_rejects_damaged_binary_with_offset(self):
        valid = bytes.fromhex("12 A6 00")
        invalid = (
            (valid + b"\x12", "неполная команда"),
            (valid + bytes.fromhex("3F 00 00"), "неизвестный код"),
            (valid + bytes.fromhex("12 A6 80"), "бит 23"),
        )
        for code, message in invalid:
            with self.subTest(message=message):
                with self.assertRaisesRegex(
                    ValueError, f"смещение 3 байт: .*{message}"
                ):
                    run_program(code)

    def test_copy_array(self):
        memory = run_program(assemble_example("copy_array.asm"))
        self.assertEqual(memory[10:13], [41, 0, 1024])
        self.assertEqual(memory[20:23], memory[10:13])
        self.assertEqual(memory[19:24], [0, 41, 0, 1024, 0])

    def test_interpreter_cli_writes_xml(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "копирование.bin"
            dump = Path(directory) / "дамп памяти.xml"
            binary.write_bytes(assemble_example("copy_array.asm"))
            subprocess.run(
                [sys.executable, "-m", "src.interpreter", str(binary),
                 str(dump), "--range", "20", "22"],
                cwd=PROJECT, check=True, capture_output=True, text=True,
            )
            root = etree.parse(dump).getroot()

        self.assertEqual(root.tag, "memory")
        self.assertEqual(root.attrib, {"start": "20", "end": "22"})
        cells = [(cell.tag, cell.get("address"), cell.text) for cell in root]
        self.assertEqual(cells, [
            ("cell", "20", "41"), ("cell", "21", "0"), ("cell", "22", "1024"),
        ])

    def test_range_includes_end_and_checks_bounds(self):
        validate_range(0, MEMORY_SIZE - 1)
        validate_range(0, 0)
        for start, end in ((-1, 0), (2, 1), (0, MEMORY_SIZE)):
            with self.subTest(start=start, end=end):
                with self.assertRaises(ValueError):
                    validate_range(start, end)

    def test_bitwise_not_and_double_inversion(self):
        memory = run_program(assemble_example("bitwise_not.asm"))
        self.assertEqual(memory[30:34], [16378, 16383, 0, 5])
