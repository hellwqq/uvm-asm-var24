"""CLI ассемблера УВМ.

Пример: python -m src.assembler programs/spec_tests.asm build/spec.bin -t
"""

import argparse
import sys

from src.asm_parser import AsmError, parse_program
from src.isa import MNEMONICS, format_fields


def build_arg_parser():
    """Создать разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Ассемблер учебной виртуальной машины (вариант 24)")
    parser.add_argument("source", help="путь к файлу с текстом программы")
    parser.add_argument("output", help="путь к двоичному файлу-результату")
    parser.add_argument("-t", "--test", action="store_true",
                        help="режим тестирования")
    return parser


def print_ir(program):
    """Вывести промежуточное представление в формате полей."""
    for index, instr in enumerate(program):
        name = MNEMONICS[instr["A"]]
        print(f"{index:3}: {name:<10} {format_fields(instr)}")


def main(argv=None):
    """Точка входа ассемблера."""
    args = build_arg_parser().parse_args(argv)
    try:
        with open(args.source, encoding="utf-8") as file:
            program = parse_program(file.read())
    except (OSError, AsmError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    if args.test:
        print_ir(program)
    print(f"Команд: {len(program)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
