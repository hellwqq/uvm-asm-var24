"""Тесты интерпретатора: память, загрузка, чтение, запись (этап 3)."""

import json
import tempfile
import unittest
from pathlib import Path

from src import interpreter
from src.asm_parser import parse_program
from src.interpreter import VirtualMachine, VMError
from src.isa import assemble

PROGRAMS = Path(__file__).resolve().parent.parent / "programs"


def run_text(text):
    """Ассемблировать текст программы и выполнить его на УВМ."""
    return VirtualMachine(assemble(parse_program(text))).run()


def run_file(name):
    """Ассемблировать и выполнить программу из папки programs."""
    return run_text((PROGRAMS / name).read_text(encoding="utf-8"))


class MemoryTest(unittest.TestCase):
    """Проверки базовых команд и модели памяти."""

    def test_load_const(self):
        """Константа (в т.ч. отрицательная) попадает в регистр."""
        machine = run_text("r1 = 96\nr2 = -7")
        self.assertEqual(machine.registers[1:3], [96, -7])

    def test_write_and_read(self):
        """Запись по адресу reg[D] + C и чтение по адресу reg[B]."""
        machine = run_text(
            "r1 = 2000\nr2 = 55\nmem[r1 + 10] = r2\n"
            "r3 = 2010\nr4 = mem[r3]")
        self.assertEqual(machine.memory[2010], 55)
        self.assertEqual(machine.registers[4], 55)

    def test_code_in_memory(self):
        """Код программы лежит в общей памяти начиная с адреса 0."""
        machine = run_text("r14 = 96")
        self.assertEqual(machine.memory[:5], [0x73, 0x60, 0, 0, 0])

    def test_address_out_of_range(self):
        """Обращение за пределы памяти вызывает ошибку."""
        with self.assertRaises(VMError):
            run_text("r1 = 70000\nr2 = mem[r1]")

    def test_copy_array(self):
        """Тестовая программа копирует массив на новый адрес."""
        machine = run_file("copy_array.asm")
        source = machine.memory[1024:1032]
        self.assertEqual(source, [5, 12, 0, 77, 3, 100, 42, 9])
        self.assertEqual(machine.memory[1100:1108], source)

    def test_cli_dump(self):
        """CLI сохраняет дамп заданного диапазона в JSON."""
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / "p.bin"
            dump = Path(tmp) / "dump.json"
            binary.write_bytes(assemble(parse_program(
                "r1 = 3000\nr2 = 9\nmem[r1] = r2")))
            code = interpreter.main(
                [str(binary), str(dump), "2999:3001"])
            self.assertEqual(code, 0)
            data = json.loads(dump.read_text(encoding="utf-8"))
        self.assertEqual(data, {"2999": 0, "3000": 9, "3001": 0})


if __name__ == "__main__":
    unittest.main()
