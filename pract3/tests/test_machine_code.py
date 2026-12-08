"""Проверки машинного кода и записи файла ассемблером."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.assembler import parse_program
from src.machine_code import encode_program


PROJECT = Path(__file__).resolve().parents[1]
SOURCE = PROJECT / "examples" / "specification.asm"
EXPECTED_CODE = bytes.fromhex("12 A6 00 98 B4 07 F2 07 50 DA AD 02")


class MachineCodeTests(unittest.TestCase):
    """Сопоставить байты ассемблера с эталоном варианта 21."""

    def test_specification_bytes(self):
        source = SOURCE.read_text(encoding="utf-8")
        self.assertEqual(encode_program(parse_program(source)), EXPECTED_CODE)

    def test_assembler_cli_writes_binary_and_shows_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "машинный код.bin"
            result = subprocess.run(
                [sys.executable, "-m", "src.assembler",
                 str(SOURCE), str(output), "--test"],
                cwd=PROJECT, check=True, capture_output=True, text=True,
            )
            self.assertEqual(output.read_bytes(), EXPECTED_CODE)

        self.assertEqual(result.stdout.splitlines(), [
            "Размер двоичного файла: 12 байт",
            "0x12, 0xA6, 0x00",
            "0x98, 0xB4, 0x07",
            "0xF2, 0x07, 0x50",
            "0xDA, 0xAD, 0x02",
        ])
