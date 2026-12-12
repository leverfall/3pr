"""Разбор исходных программ УВМ."""

import argparse
from pathlib import Path

from .isa import OPERATIONS, Instruction
from .machine_code import encode, format_bytes


def parse_number(text):
    """Принять десятичное число или число с префиксом 0x/0o/0b."""
    try:
        return int(text, 10)
    except ValueError:
        return int(text, 0)


def parse_instruction(text):
    """Разобрать мнемонику и проверить поля операндов."""
    mnemonic, *operand_text = text.split(maxsplit=1)
    name = mnemonic.upper()
    if name not in OPERATIONS:
        raise ValueError(f"неизвестная команда {name}")
    fields = OPERATIONS[name].fields
    arguments = operand_text[0].split(",") if operand_text else []
    if len(arguments) != len(fields):
        raise ValueError(f"{name} требует {len(fields)} операнда")
    values = tuple(parse_number(argument.strip()) for argument in arguments)
    for letter, field, value in zip("BCD", fields, values):
        low, high = field.bounds()
        if not low <= value <= high:
            raise ValueError(f"поле {letter}: {value} вне [{low}, {high}]")
    return Instruction(name, values)


def parse_program(source):
    """Разобрать программу и добавить номер строки к диагностике."""
    instructions = []
    for line_number, line in enumerate(source.splitlines(), start=1):
        command = line.partition(";")[0].strip()
        if command:
            try:
                instructions.append(parse_instruction(command))
            except ValueError as error:
                raise ValueError(f"строка {line_number}: {error}") from error
    return instructions


def main():
    """Запустить CLI ассемблера."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ, вариант 16")
    parser.add_argument("source", type=Path, help="исходный файл")
    parser.add_argument("output", type=Path, help="выходной двоичный файл")
    parser.add_argument("--test-mode", action="store_true")
    args = parser.parse_args()
    try:
        source = args.source.read_text(encoding="utf-8-sig")
        instructions = parse_program(source)
        words = [encode(instruction) for instruction in instructions]
        size = args.output.write_bytes(b"".join(words))
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")
    print(f"Размер двоичного файла: {size} байт")
    if args.test_mode:
        for word in words:
            print(format_bytes(word))


if __name__ == "__main__":
    main()
