"""Проверки разбора языка ассемблера."""

import unittest
from pathlib import Path

from src.assembler import parse_program
from src.instruction import Instruction


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class ParserTests(unittest.TestCase):
    """Поля из спецификации и проверки входного синтаксиса."""

    def test_specification_fields(self):
        source = (EXAMPLES / "specification.asm").read_text(encoding="utf-8")
        self.assertEqual(parse_program(source), [
            Instruction(18, 664, 0),
            Instruction(24, 2, 986),
            Instruction(50, 31, 5),
            Instruction(26, 7, 342),
        ])

    def test_comments_case_and_hex(self):
        source = "; начало\n\n  LDI R7, 0x3FFF ; максимум\n"
        self.assertEqual(parse_program(source), [Instruction(18, 16383, 7)])

    def test_invalid_instructions_report_line_number(self):
        invalid = (
            "unknown r0, 1", "ldi r0", "ldi r0, 1, 2", "ldi r8, 0",
            "ldi r0, -1", "ldi r0, 16384", "load r0, 2",
            "store [0x4000], r0", "not [word], r0",
        )
        for line in invalid:
            with self.subTest(line=line):
                with self.assertRaisesRegex(ValueError, "строка 2:"):
                    parse_program(f"; комментарий\n{line}")
