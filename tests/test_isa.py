"""Тесты кодирования команд в машинный код (этап 2)."""

import tempfile
import unittest
from pathlib import Path

from src.assembler import translate
from src.isa import decode, encode

PROGRAMS = Path(__file__).resolve().parent.parent / "programs"

SPEC = [
    ({"A": 3, "B": 14, "C": 96}, [0x73, 0x60, 0x00, 0x00, 0x00]),
    ({"A": 0, "B": 7, "C": 27}, [0x38, 0x1B, 0x00, 0x00, 0x00]),
    ({"A": 1, "B": 6, "C": 81, "D": 24}, [0x31, 0x51, 0x0C, 0x00, 0x00]),
    ({"A": 6, "B": 14, "C": 11}, [0x76, 0x0B, 0x00, 0x00, 0x00]),
]


class EncodingTest(unittest.TestCase):
    """Проверки байтового представления команд."""

    def test_spec_bytes(self):
        """Байты совпадают с тестами из спецификации УВМ."""
        for fields, expected in SPEC:
            with self.subTest(fields=fields):
                self.assertEqual(encode(fields), bytes(expected))

    def test_decode_roundtrip(self):
        """decode() восстанавливает поля из байтов."""
        for fields, expected in SPEC:
            with self.subTest(fields=fields):
                self.assertEqual(decode(bytes(expected)), fields)

    def test_max_const(self):
        """Константа занимает биты 8-35."""
        data = encode({"A": 3, "B": 0, "C": (1 << 28) - 1})
        self.assertEqual(data, bytes([0x03, 0xFF, 0xFF, 0xFF, 0x0F]))

    def test_bad_opcode(self):
        """Неизвестный код операции отвергается."""
        with self.assertRaises(ValueError):
            decode(bytes([0x07, 0, 0, 0, 0]))

    def test_spec_file(self):
        """Ассемблирование spec_tests.asm даёт все байты из спецификации."""
        expected = bytes(b for _, line in SPEC for b in line)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "spec.bin"
            _, size = translate(PROGRAMS / "spec_tests.asm", out)
            self.assertEqual(out.read_bytes(), expected)
            self.assertEqual(size, len(expected))


if __name__ == "__main__":
    unittest.main()
