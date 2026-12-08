"""Преобразование между полями команды и машинным кодом."""

from .instruction import COMMANDS, OPCODE_BITS, OPERAND_BITS


INSTRUCTION_BYTES = 3
BYTE_ORDER = "little"
COMMANDS_BY_OPCODE = {command.opcode: command for command in COMMANDS.values()}


def encode_instruction(instruction):
    """Упаковать A, B и C в три байта, начиная с младших битов."""
    opcode, b, c = instruction
    command = COMMANDS_BY_OPCODE[opcode]
    c_offset = OPCODE_BITS + OPERAND_BITS[command.b_kind]
    word = opcode | (b << OPCODE_BITS) | (c << c_offset)
    return word.to_bytes(INSTRUCTION_BYTES, BYTE_ORDER)


def encode_program(instructions):
    """Собрать машинный код из последовательности трёхбайтных команд."""
    return b"".join(encode_instruction(item) for item in instructions)
