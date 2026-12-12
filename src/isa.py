"""Описание форматов команд УВМ."""

from dataclasses import dataclass

OPCODE_BITS = 6
ADDRESS_BITS = 18
CONSTANT_BITS = 28
OFFSET_BITS = 8
WORD_BYTES = 8
MEMORY_SIZE = 1 << ADDRESS_BITS


@dataclass(frozen=True)
class Field:
    """Битовое поле операнда."""

    shift: int
    width: int
    signed: bool = False

    def bounds(self):
        """Вернуть минимальное и максимальное значения поля."""
        if self.signed:
            limit = 1 << (self.width - 1)
            return -limit, limit - 1
        return 0, (1 << self.width) - 1


@dataclass(frozen=True)
class Operation:
    """Код операции и поля её операндов."""

    opcode: int
    fields: tuple[Field, ...]


B = Field(OPCODE_BITS, ADDRESS_BITS)
C_ADDRESS = Field(24, ADDRESS_BITS)
OPERATIONS = {
    "LOAD": Operation(41, (B, Field(24, CONSTANT_BITS, signed=True))),
    "READ": Operation(18, (B, C_ADDRESS)),
    "WRITE": Operation(
        12, (B, Field(24, OFFSET_BITS), Field(32, ADDRESS_BITS))
    ),
    "ABS": Operation(55, (B, C_ADDRESS)),
}
MNEMONICS = {operation.opcode: name for name, operation in OPERATIONS.items()}


@dataclass(frozen=True)
class Instruction:
    """Промежуточное представление одной команды."""

    name: str
    operands: tuple[int, ...]

    def fields_text(self):
        """Представить команду как пару или набор полей спецификации."""
        opcode = OPERATIONS[self.name].opcode
        values = (opcode, *self.operands)
        return ", ".join(
            f"{name}={value}" for name, value in zip("ABCD", values)
        )
