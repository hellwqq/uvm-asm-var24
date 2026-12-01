"""Интерпретатор УВМ (вариант 24).

Память команд и данных объединена: программа загружается в ячейки,
начиная с адреса 0 (одна ячейка - один байт кода), данные хранятся
в тех же ячейках по более старшим адресам.

Пример: python -m src.interpreter build/copy.bin build/dump.json 1024:1039
"""

import argparse
import json
import sys
from pathlib import Path

from src.isa import (
    COMMAND_SIZE, CONST_BITS, OP_LOAD, OP_READ, OP_SGN, OP_WRITE,
    REGISTER_COUNT, decode,
)

MEMORY_SIZE = 1 << 16
BYTE_MAX = 0xFF


class VMError(Exception):
    """Ошибка выполнения программы."""


def sign_extend(value, bits):
    """Интерпретировать value как число в дополнительном коде."""
    sign_bit = 1 << (bits - 1)
    return (value ^ sign_bit) - sign_bit


def sgn(value):
    """Знак числа: -1, 0 или 1."""
    return (value > 0) - (value < 0)


class VirtualMachine:
    """Модель УВМ: 32 регистра и общая память команд и данных."""

    def __init__(self, code, memory_size=MEMORY_SIZE):
        """Загрузить машинный код в память начиная с адреса 0."""
        if len(code) > memory_size:
            raise VMError("программа не помещается в память")
        self.memory = [0] * memory_size
        self.memory[:len(code)] = list(code)
        self.registers = [0] * REGISTER_COUNT
        self.code_size = len(code)
        self.pc = 0
        self.steps = 0
        self.handlers = {
            OP_LOAD: self.op_load,
            OP_READ: self.op_read,
            OP_WRITE: self.op_write,
            OP_SGN: self.op_sgn,
        }

    def address(self, value):
        """Проверить, что адрес лежит в пределах памяти."""
        if not 0 <= value < len(self.memory):
            raise VMError(f"адрес {value} вне памяти")
        return value

    def fetch(self):
        """Прочитать очередную команду из памяти и декодировать её."""
        cells = self.memory[self.pc:self.pc + COMMAND_SIZE]
        if any(not 0 <= cell <= BYTE_MAX for cell in cells):
            raise VMError(f"по адресу {self.pc} нет корректной команды")
        try:
            return decode(bytes(cells))
        except ValueError as error:
            raise VMError(f"адрес {self.pc}: {error}") from error

    def op_load(self, cmd):
        """Загрузка константы: reg[B] = C."""
        self.registers[cmd["B"]] = sign_extend(cmd["C"], CONST_BITS)

    def op_read(self, cmd):
        """Чтение из памяти: reg[C] = mem[reg[B]]."""
        addr = self.address(self.registers[cmd["B"]])
        self.registers[cmd["C"]] = self.memory[addr]

    def op_write(self, cmd):
        """Запись в память: mem[reg[D] + C] = reg[B]."""
        addr = self.address(self.registers[cmd["D"]] + cmd["C"])
        self.memory[addr] = self.registers[cmd["B"]]

    def op_sgn(self, cmd):
        """Унарная операция: reg[C] = sgn(mem[reg[B]])."""
        addr = self.address(self.registers[cmd["B"]])
        self.registers[cmd["C"]] = sgn(self.memory[addr])

    def step(self):
        """Выполнить одну команду."""
        cmd = self.fetch()
        if cmd["A"] not in self.handlers:
            raise VMError(f"команда A={cmd['A']} не поддерживается")
        self.handlers[cmd["A"]](cmd)
        self.pc += COMMAND_SIZE
        self.steps += 1

    def run(self):
        """Выполнять команды, пока не закончится код программы."""
        while self.pc < self.code_size:
            self.step()
        return self

    def dump(self, start, end):
        """Вернуть словарь {адрес: значение} для диапазона [start, end]."""
        self.address(start)
        self.address(end)
        return {str(addr): self.memory[addr]
                for addr in range(start, end + 1)}


def parse_range(text):
    """Разобрать диапазон адресов вида 'START:END' (включительно)."""
    try:
        start, end = (int(part, 0) for part in text.split(":"))
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            "диапазон задаётся как START:END, например 1024:1039"
        ) from error
    if start > end:
        raise argparse.ArgumentTypeError("START больше END")
    return start, end


def build_arg_parser():
    """Создать разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Интерпретатор учебной виртуальной машины (вариант 24)")
    parser.add_argument("binary", help="двоичный файл с программой")
    parser.add_argument("dump", help="JSON-файл для дампа памяти")
    parser.add_argument("range", type=parse_range,
                        help="диапазон адресов дампа START:END")
    return parser


def main(argv=None):
    """Точка входа интерпретатора."""
    args = build_arg_parser().parse_args(argv)
    try:
        code = Path(args.binary).read_bytes()
        machine = VirtualMachine(code).run()
        memory = machine.dump(*args.range)
    except (OSError, VMError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    out = Path(args.dump)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(memory, indent=2), encoding="utf-8")
    print(f"Выполнено команд: {machine.steps}. Дамп {args.range[0]}.."
          f"{args.range[1]} сохранён в {args.dump}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
