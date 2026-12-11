"""Проверки машинного кода по спецификации УВМ."""

import unittest
from pathlib import Path

from src.assembler import parse_program
from src.machine_code import decode, encode

SPEC = Path(__file__).with_name("spec.asm")
EXPECTED = (
    "29 88 00 FD 00 00 00 00",
    "D2 74 00 D6 01 00 00 00",
    "8C E1 00 3C 35 00 00 00",
    "B7 C5 00 7A 00 00 00 00",
)


class MachineCodeTests(unittest.TestCase):
    """Контрольные байты и знаковые константы."""

    def test_bytes_match_specification(self):
        """Все четыре слова совпадают с контрольными примерами."""
        instructions = parse_program(SPEC.read_text(encoding="utf-8"))
        self.assertEqual(len(instructions), len(EXPECTED))
        for instruction, expected in zip(instructions, EXPECTED):
            with self.subTest(instruction=instruction.name):
                raw = bytes.fromhex(expected)
                self.assertEqual(encode(instruction), raw)
                self.assertEqual(decode(raw), instruction)

    def test_signed_constant_round_trip(self):
        """Отрицательная граница сохраняется после декодирования."""
        instruction, = parse_program("LOAD 262143, -134217728")
        self.assertEqual(decode(encode(instruction)), instruction)
