"""Форматы команд и промежуточное представление УВМ."""

from typing import NamedTuple


OPCODE_BITS = 6
REGISTER_BITS = 3
ADDRESS_BITS = 14
CONSTANT_BITS = 14

LOAD_CONSTANT = 18
LOAD_MEMORY = 24
STORE_MEMORY = 50
BITWISE_NOT = 26

OPERAND_BITS = {
    "register": REGISTER_BITS,
    "address": ADDRESS_BITS,
    "constant": CONSTANT_BITS,
}


class Instruction(NamedTuple):
    """Значения полей A, B и C одной команды."""

    opcode: int
    b: int
    c: int


class Command(NamedTuple):
    """Код операции, типы полей B и C и положение приёмника."""

    opcode: int
    b_kind: str
    c_kind: str
    destination_in_b: bool


COMMANDS = {
    "ldi": Command(LOAD_CONSTANT, "constant", "register", False),
    "load": Command(LOAD_MEMORY, "register", "address", True),
    "store": Command(STORE_MEMORY, "address", "register", True),
    "not": Command(BITWISE_NOT, "register", "address", False),
}
