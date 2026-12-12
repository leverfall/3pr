"""Проверки исполнения и экспорта памяти."""

import csv
import tempfile
import unittest
from pathlib import Path

from src.assembler import parse_program
from src.interpreter import dump_memory, run
from src.machine_code import encode


def run_source(source):
    """Собрать и выполнить программу из строки."""
    return run(b"".join(map(encode, parse_program(source))))


def run_example(filename):
    """Выполнить пример из каталога tests."""
    path = Path(__file__).with_name(filename)
    return run_source(path.read_text(encoding="utf-8"))


class InterpreterTests(unittest.TestCase):
    """Тест копирования массива и обработка ошибок."""

    def test_copy_and_dump(self):
        """READ и WRITE копируют массив, CSV сохраняет его значения."""
        memory = run_example("copy.asm")
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "copy.csv"
            dump_memory(memory, output, 100, 102)
            with output.open(encoding="utf-8", newline="") as stream:
                rows = list(csv.reader(stream))
        self.assertEqual(
            rows,
            [["address", "value"], ["100", "7"], ["101", "-3"], ["102", "42"]],
        )

    def test_incomplete_instruction(self):
        """Неполное слово отклоняется."""
        with self.assertRaisesRegex(ValueError, "неполная команда"):
            run(b"\x00")

    def test_out_of_bounds_effective_address(self):
        """Косвенная запись проверяет вычисленный адрес."""
        with self.assertRaisesRegex(ValueError, "команда 2"):
            run_source("LOAD 2, 262143\nWRITE 0, 1, 2")
