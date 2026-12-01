"""Тесты команды sgn() (этап 4)."""

import unittest

from src.interpreter import sgn
from tests.test_interpreter import run_file, run_text


class SgnTest(unittest.TestCase):
    """Проверки унарной операции sgn()."""

    def test_sgn_function(self):
        """Функция знака для отрицательных, нуля и положительных."""
        self.assertEqual([sgn(v) for v in (-5, 0, 9)], [-1, 0, 1])

    def test_sgn_command(self):
        """reg[C] = sgn(mem[reg[B]])."""
        machine = run_text(
            "r1 = 2000\nr2 = -3\nmem[r1] = r2\nr11 = sgn(mem[r1])")
        self.assertEqual(machine.registers[11], -1)

    def test_sgn_program(self):
        """Тестовая программа сохраняет результаты sgn() в память."""
        machine = run_file("sgn_test.asm")
        self.assertEqual(machine.memory[1024:1029],
                         [-42, 0, 17, -134217728, 134217727])
        self.assertEqual(machine.memory[1032:1037], [-1, 0, 1, -1, 1])


if __name__ == "__main__":
    unittest.main()
