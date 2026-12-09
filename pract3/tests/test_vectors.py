"""Проверка поэлементной инверсии трёх векторов длины семь."""

import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as etree

from src.interpreter import run_program, write_dump
from test_interpreter import assemble_example


SOURCE_START = 100
RESULT_START = 200
VECTOR_LENGTH = 7
RESULT_END = RESULT_START + VECTOR_LENGTH - 1

CASES = (
    ("vector_small.asm",
     [1, 2, 3, 4, 5, 6, 7],
     [16382, 16381, 16380, 16379, 16378, 16377, 16376]),
    ("vector_bounds.asm",
     [0, 16383, 8192, 8191, 1, 16382, 8193],
     [16383, 0, 8191, 8192, 16382, 1, 8190]),
    ("vector_masks.asm",
     [5461, 10922, 3855, 12528, 4660, 4096, 13107],
     [10922, 5461, 12528, 3855, 11723, 12287, 3276]),
)


class VectorTests(unittest.TestCase):
    """Проверить входной вектор и значения по адресам в XML-дампе."""

    def test_vector_examples(self):
        for name, original, expected in CASES:
            with self.subTest(example=name):
                memory = run_program(assemble_example(name))
                source = memory[SOURCE_START:SOURCE_START + VECTOR_LENGTH]
                self.assertEqual(source, original)

                with tempfile.TemporaryDirectory() as directory:
                    dump = Path(directory) / "vector.xml"
                    write_dump(memory, RESULT_START, RESULT_END, dump)
                    cells = etree.parse(dump).getroot().findall("cell")

                addresses = [int(cell.attrib["address"]) for cell in cells]
                self.assertEqual(
                    addresses, list(range(RESULT_START, RESULT_END + 1))
                )
                self.assertEqual([int(cell.text) for cell in cells], expected)
