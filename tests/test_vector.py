"""Тесты тестовой задачи: sgn() над вектором длины 6 (этап 5)."""

import unittest

from tests.test_interpreter import run_file

SRC = 1024
DST = 1040
LENGTH = 6

CASES = {
    "sgn_vector_1.asm": [-5, 0, 7, -1, 100, 0],
    "sgn_vector_2.asm": [3, 8, -2, -9, 15, -134217728],
    "sgn_vector_3.asm": [0, 0, 134217727, -1, 0, 1],
}
EXPECTED = {
    "sgn_vector_1.asm": [-1, 0, 1, -1, 1, 0],
    "sgn_vector_2.asm": [1, 1, -1, -1, 1, -1],
    "sgn_vector_3.asm": [0, 0, 1, -1, 0, 1],
}


class VectorTest(unittest.TestCase):
    """Дамп памяти соответствует условию задачи для трёх примеров."""

    def test_examples(self):
        """Исходный вектор не изменён, результат = sgn поэлементно."""
        for name, source in CASES.items():
            with self.subTest(program=name):
                memory = run_file(name).memory
                self.assertEqual(memory[SRC:SRC + LENGTH], source)
                self.assertEqual(memory[DST:DST + LENGTH], EXPECTED[name])

    def test_gap_untouched(self):
        """Ячейки между векторами остаются нулевыми."""
        memory = run_file("sgn_vector_1.asm").memory
        self.assertEqual(memory[SRC + LENGTH:DST], [0] * (DST - SRC - LENGTH))


if __name__ == "__main__":
    unittest.main()
