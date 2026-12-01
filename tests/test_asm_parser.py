"""Тесты трансляции в промежуточное представление (этап 1)."""

import unittest
from pathlib import Path

from src.asm_parser import AsmError, parse_line, parse_program

PROGRAMS = Path(__file__).resolve().parent.parent / "programs"

SPEC_FIELDS = [
    {"A": 3, "B": 14, "C": 96},
    {"A": 0, "B": 7, "C": 27},
    {"A": 1, "B": 6, "C": 81, "D": 24},
    {"A": 6, "B": 14, "C": 11},
]


class ParserTest(unittest.TestCase):
    """Проверки разбора отдельных команд и программ."""

    def test_spec_program(self):
        """Поля совпадают с тестами из спецификации УВМ."""
        text = (PROGRAMS / "spec_tests.asm").read_text(encoding="utf-8")
        self.assertEqual(parse_program(text), SPEC_FIELDS)

    def test_write_without_offset(self):
        """Смещение в записи можно опустить."""
        self.assertEqual(parse_line("mem[r2] = r1"),
                         {"A": 1, "B": 1, "C": 0, "D": 2})

    def test_negative_const(self):
        """Отрицательная константа хранится в дополнительном коде."""
        self.assertEqual(parse_line("r1 = -1")["C"], (1 << 28) - 1)

    def test_hex_const_and_case(self):
        """Шестнадцатеричные числа и регистр букв."""
        self.assertEqual(parse_line("R1 = 0x10"),
                         {"A": 3, "B": 1, "C": 16})

    def test_comments_and_blank_lines(self):
        """Комментарии и пустые строки пропускаются."""
        text = "; заголовок\n\n r1 = 5  # пять\n"
        self.assertEqual(parse_program(text),
                         [{"A": 3, "B": 1, "C": 5}])

    def test_errors(self):
        """Ошибочные строки дают AsmError с номером строки."""
        bad = ["r32 = 1", "mem[r1 + 200] = r2", "r1 = r2", "jmp 5",
               "r1 = 999999999"]
        for line in bad:
            with self.subTest(line=line):
                with self.assertRaises(AsmError) as ctx:
                    parse_program("r0 = 0\n" + line)
                self.assertEqual(ctx.exception.line_no, 2)


if __name__ == "__main__":
    unittest.main()
