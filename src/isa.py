"""Спецификация системы команд УВМ (вариант 24).

Каждая команда занимает 5 байт. Поле A (биты 0-2) - код операции.
Промежуточное представление команды - словарь вида
``{"A": 3, "B": 14, "C": 96}``.
"""

COMMAND_SIZE = 5
CONST_BITS = 28
REGISTER_COUNT = 32

OP_READ = 0
OP_WRITE = 1
OP_LOAD = 3
OP_SGN = 6

LAYOUTS = {
    OP_LOAD: (("A", 0, 3), ("B", 3, 5), ("C", 8, CONST_BITS)),
    OP_READ: (("A", 0, 3), ("B", 3, 5), ("C", 8, 5)),
    OP_WRITE: (("A", 0, 3), ("B", 3, 5), ("C", 8, 7), ("D", 15, 5)),
    OP_SGN: (("A", 0, 3), ("B", 3, 5), ("C", 8, 5)),
}

MNEMONICS = {
    OP_LOAD: "load_const",
    OP_READ: "read_mem",
    OP_WRITE: "write_mem",
    OP_SGN: "sgn",
}


def field_widths(opcode):
    """Вернуть словарь {имя поля: ширина в битах} для кода операции."""
    if opcode not in LAYOUTS:
        raise ValueError(f"неизвестный код операции: {opcode}")
    return {name: width for name, _, width in LAYOUTS[opcode]}


def check_fields(instr):
    """Проверить, что все поля команды помещаются в свои разряды."""
    widths = field_widths(instr["A"])
    if set(widths) != set(instr):
        raise ValueError(f"неверный набор полей: {sorted(instr)}")
    for name, width in widths.items():
        value = instr[name]
        if not 0 <= value < (1 << width):
            raise ValueError(
                f"поле {name}={value} не помещается в {width} бит"
            )
    return instr


def encode(instr):
    """Перевести команду в 5 байт машинного кода (little-endian)."""
    check_fields(instr)
    word = 0
    for name, low, _ in LAYOUTS[instr["A"]]:
        word |= instr[name] << low
    return word.to_bytes(COMMAND_SIZE, "little")


def decode(data):
    """Перевести 5 байт машинного кода обратно в словарь полей."""
    if len(data) != COMMAND_SIZE:
        raise ValueError(f"команда должна занимать {COMMAND_SIZE} байт")
    word = int.from_bytes(data, "little")
    opcode = word & 0b111
    if opcode not in LAYOUTS:
        raise ValueError(f"неизвестный код операции: {opcode}")
    return {name: (word >> low) & ((1 << width) - 1)
            for name, low, width in LAYOUTS[opcode]}


def assemble(program):
    """Перевести список команд в последовательность байтов."""
    return b"".join(encode(instr) for instr in program)


def format_bytes(data):
    """Вернуть строку вида '0x73, 0x60, ...' как в спецификации."""
    return ", ".join(f"0x{byte:02X}" for byte in data)


def format_fields(instr):
    """Вернуть строку вида 'A=3, B=14, C=96' как в спецификации."""
    order = [name for name, _, _ in LAYOUTS[instr["A"]]]
    return ", ".join(f"{name}={instr[name]}" for name in order)
