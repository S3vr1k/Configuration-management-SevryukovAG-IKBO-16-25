"""Преобразование между полями команды и машинным кодом."""

from .instruction import COMMANDS, OPCODE_BITS, OPERAND_BITS, Instruction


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


def decode_instruction(chunk):
    """Считать поля A, B и C и проверить код операции и старший бит."""
    if len(chunk) != INSTRUCTION_BYTES:
        raise ValueError("неполная команда")

    word = int.from_bytes(chunk, BYTE_ORDER)
    opcode = word & ((1 << OPCODE_BITS) - 1)
    command = COMMANDS_BY_OPCODE.get(opcode)
    if command is None:
        raise ValueError(f"неизвестный код операции {opcode}")

    b_bits = OPERAND_BITS[command.b_kind]
    c_bits = OPERAND_BITS[command.c_kind]
    c_offset = OPCODE_BITS + b_bits
    if word >> (c_offset + c_bits):
        raise ValueError("зарезервированный бит 23 должен быть нулём")

    b = (word >> OPCODE_BITS) & ((1 << b_bits) - 1)
    c = word >> c_offset
    return Instruction(opcode, b, c)
