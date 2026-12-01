"""Разбор текста на языке ассемблера УВМ в промежуточное представление.

Синтаксис ("алгебраический"):

    r14 = 96                  загрузка константы
    r27 = mem[r7]             чтение из памяти
    mem[r24 + 81] = r6        запись в память (смещение можно опустить)
    r11 = sgn(mem[r14])       унарная операция sgn()

Комментарии начинаются с '#' или ';' и продолжаются до конца строки.
"""

import re

from src.isa import (
    CONST_BITS, OP_LOAD, OP_READ, OP_SGN, OP_WRITE, check_fields,
)

REG = r"r(\d+)"
NUMBER = r"([-+]?(?:0x[0-9a-f]+|0b[01]+|\d+))"
MAX_CONST = (1 << (CONST_BITS - 1)) - 1
MIN_CONST = -(1 << (CONST_BITS - 1))


class AsmError(Exception):
    """Ошибка трансляции с указанием номера строки."""

    def __init__(self, line_no, message):
        """Сохранить номер строки и текст ошибки."""
        super().__init__(f"строка {line_no}: {message}")
        self.line_no = line_no


def encode_const(value):
    """Перевести знаковую константу в 28-битный дополнительный код."""
    if not MIN_CONST <= value <= MAX_CONST:
        raise ValueError(
            f"константа {value} вне диапазона [{MIN_CONST}, {MAX_CONST}]"
        )
    return value & ((1 << CONST_BITS) - 1)


def build_load(match):
    """r<B> = <константа>."""
    reg, value = match.groups()
    return {"A": OP_LOAD, "B": int(reg),
            "C": encode_const(int(value, 0))}


def build_read(match):
    """r<C> = mem[r<B>]."""
    dst, src = match.groups()
    return {"A": OP_READ, "B": int(src), "C": int(dst)}


def build_write(match):
    """mem[r<D> + <C>] = r<B>."""
    base, offset, src = match.groups()
    return {"A": OP_WRITE, "B": int(src),
            "C": int(offset or "0", 0), "D": int(base)}


def build_sgn(match):
    """r<C> = sgn(mem[r<B>])."""
    dst, src = match.groups()
    return {"A": OP_SGN, "B": int(src), "C": int(dst)}


PATTERNS = (
    (rf"{REG}\s*=\s*sgn\(\s*mem\[\s*{REG}\s*\]\s*\)", build_sgn),
    (rf"{REG}\s*=\s*mem\[\s*{REG}\s*\]", build_read),
    (rf"mem\[\s*{REG}\s*(?:\+\s*{NUMBER}\s*)?\]\s*=\s*{REG}",
     build_write),
    (rf"{REG}\s*=\s*{NUMBER}", build_load),
)
COMPILED = tuple(
    (re.compile(pattern, re.IGNORECASE), builder)
    for pattern, builder in PATTERNS
)


def strip_comment(line):
    """Удалить комментарий и пробелы по краям строки."""
    return re.split(r"[#;]", line, maxsplit=1)[0].strip()


def parse_line(text):
    """Разобрать одну строку без комментария в команду (словарь)."""
    for regex, builder in COMPILED:
        match = regex.fullmatch(text)
        if match:
            return check_fields(builder(match))
    raise ValueError(f"неизвестная команда: '{text}'")


def parse_program(source):
    """Перевести текст программы в промежуточное представление.

    Возвращает список словарей с полями команд A, B, C, D.
    """
    program = []
    for line_no, line in enumerate(source.splitlines(), start=1):
        text = strip_comment(line)
        if not text:
            continue
        try:
            program.append(parse_line(text))
        except ValueError as error:
            raise AsmError(line_no, str(error)) from error
    return program
