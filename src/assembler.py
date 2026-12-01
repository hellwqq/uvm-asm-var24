"""CLI ассемблера УВМ.

Пример: python -m src.assembler programs/spec_tests.asm build/spec.bin -t
"""

import argparse
import sys
from pathlib import Path

from src.asm_parser import AsmError, parse_program
from src.isa import (
    MNEMONICS, assemble, encode, format_bytes, format_fields,
)


def build_arg_parser():
    """Создать разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Ассемблер учебной виртуальной машины (вариант 24)")
    parser.add_argument("source", help="путь к файлу с текстом программы")
    parser.add_argument("output", help="путь к двоичному файлу-результату")
    parser.add_argument("-t", "--test", action="store_true",
                        help="режим тестирования")
    return parser


def print_test_output(program):
    """Вывести поля и байты каждой команды (режим тестирования)."""
    for index, instr in enumerate(program):
        name = MNEMONICS[instr["A"]]
        print(f"{index:3}: {name:<10} {format_fields(instr)}")
        print(f"     {format_bytes(encode(instr))}")


def translate(source_path, output_path):
    """Ассемблировать файл и записать машинный код.

    Возвращает программу в промежуточном представлении и размер
    результата в байтах.
    """
    source = Path(source_path).read_text(encoding="utf-8")
    program = parse_program(source)
    code = assemble(program)
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(code)
    return program, len(code)


def main(argv=None):
    """Точка входа ассемблера."""
    args = build_arg_parser().parse_args(argv)
    try:
        program, size = translate(args.source, args.output)
    except (OSError, AsmError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    if args.test:
        print_test_output(program)
    print(f"Команд: {len(program)}, размер файла {args.output}: "
          f"{size} байт")
    return 0


if __name__ == "__main__":
    sys.exit(main())
