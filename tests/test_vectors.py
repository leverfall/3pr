"""Проверки трёх программ по тестовой задаче."""

import unittest

from test_interpreter import run_example

CASES = (
    ("vector_mixed.asm",
     [5, -12, 0, -1, 8, -99, 17, -4],
     [5, 12, 0, 1, 8, 99, 17, 4]),
    ("vector_negative.asm",
     [-1, -2, -3, -4, -5, -6, -7, -8],
     [1, 2, 3, 4, 5, 6, 7, 8]),
    ("vector_limits.asm",
     [-134217728, 134217727, 0, -64, 64, -1024, 1024, -17],
     [134217728, 134217727, 0, 64, 64, 1024, 1024, 17]),
)


class VectorTests(unittest.TestCase):
    """Проверить исходный и результирующий векторы."""

    def test_examples(self):
        """Все три программы записывают модули в отдельный вектор."""
        for filename, original, expected in CASES:
            with self.subTest(program=filename):
                memory = run_example(filename)
                self.assertEqual(memory.cells[100:108], original)
                self.assertEqual(memory.cells[300:308], expected)
