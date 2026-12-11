"""Упаковка и чтение 64-битных слов УВМ."""

from .isa import MNEMONICS, OPCODE_BITS, OPERATIONS, WORD_BYTES, Instruction


def encode(instruction):
    """Упаковать проверенную инструкцию в восьмибайтное слово."""
    operation = OPERATIONS[instruction.name]
    word = operation.opcode
    for field, value in zip(operation.fields, instruction.operands):
        mask = (1 << field.width) - 1
        word |= (value & mask) << field.shift
    return word.to_bytes(WORD_BYTES, "little")


def decode_field(word, field):
    """Извлечь поле с учётом его знаковости."""
    modulus = 1 << field.width
    value = (word >> field.shift) & (modulus - 1)
    if field.signed and value >= modulus // 2:
        value -= modulus
    return value


def decode(raw):
    """Восстановить промежуточную инструкцию из машинного слова."""
    if len(raw) != WORD_BYTES:
        raise ValueError(f"размер команды должен быть {WORD_BYTES} байт")
    word = int.from_bytes(raw, "little")
    opcode = word & ((1 << OPCODE_BITS) - 1)
    if opcode not in MNEMONICS:
        raise ValueError(f"неизвестный код операции {opcode}")
    name = MNEMONICS[opcode]
    fields = OPERATIONS[name].fields
    return Instruction(name, tuple(decode_field(word, f) for f in fields))


def format_bytes(raw):
    """Представить последовательность байтов как в спецификации."""
    return ", ".join(f"0x{value:02X}" for value in raw)
