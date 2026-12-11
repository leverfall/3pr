"""Проверки косвенной адресации и модуля числа."""

import unittest

from test_interpreter import run_example, run_source


class AbsTests(unittest.TestCase):
    """Тесты операции ABS."""

    def test_indirect_operand(self):
        """Операнд читается через указатель, результат пишется отдельно."""
        memory = run_example("abs.asm")
        self.assertEqual(memory.read(10), -42)
        self.assertEqual(memory.read(20), 10)
        self.assertEqual(memory.read(30), 42)

    def test_minimum_constant(self):
        """Память данных хранит полный результат вычисления модуля."""
        memory = run_source("LOAD 10, -134217728\nLOAD 20, 10\nABS 20, 30")
        self.assertEqual(memory.read(30), 134217728)
