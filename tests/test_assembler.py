"""Проверки промежуточного представления."""

import unittest
from pathlib import Path

from src.assembler import parse_program

SPEC = Path(__file__).with_name("spec.asm")


class AssemblerTests(unittest.TestCase):
    """Контрольные поля и диагностика входных данных."""

    def test_specification_fields(self):
        """Поля четырёх команд совпадают с PDF."""
        instructions = parse_program(SPEC.read_text(encoding="utf-8"))
        self.assertEqual(
            [instruction.fields_text() for instruction in instructions],
            [
                "A=41, B=544, C=253",
                "A=18, B=467, C=470",
                "A=12, B=902, C=60, D=53",
                "A=55, B=790, C=122",
            ],
        )

    def test_invalid_address_has_line_number(self):
        """Сообщение сохраняет номер строки исходника."""
        with self.assertRaisesRegex(ValueError, "строка 2"):
            parse_program("; комментарий\nREAD 262144, 0")
