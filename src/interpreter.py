"""Исполнение машинного кода и экспорт памяти УВМ."""

import argparse
import csv
from pathlib import Path

from .isa import MEMORY_SIZE, WORD_BYTES
from .machine_code import decode


def check_address(address):
    """Проверить адрес, включая вычисленные адреса."""
    if not 0 <= address < MEMORY_SIZE:
        raise ValueError(f"адрес памяти вне диапазона: {address}")


class Memory:
    """Память данных с нулевой инициализацией."""

    def __init__(self):
        self.cells = [0] * MEMORY_SIZE

    def read(self, address):
        """Прочитать ячейку по проверенному адресу."""
        check_address(address)
        return self.cells[address]

    def write(self, address, value):
        """Записать ячейку по проверенному адресу."""
        check_address(address)
        self.cells[address] = value


def execute(instruction, memory):
    """Выполнить одну декодированную инструкцию."""
    name = instruction.name
    b, c, *extra = instruction.operands
    if name == "LOAD":
        memory.write(b, c)
    elif name == "READ":
        memory.write(b, memory.read(c))
    elif name == "WRITE":
        d, = extra
        memory.write(memory.read(d) + c, memory.read(b))
    elif name == "ABS":
        address = memory.read(b)
        memory.write(c, abs(memory.read(address)))


def run(program):
    """Выполнить машинные слова из отдельной памяти команд."""
    if len(program) % WORD_BYTES:
        raise ValueError("в конце программы находится неполная команда")
    memory = Memory()
    for offset in range(0, len(program), WORD_BYTES):
        try:
            instruction = decode(program[offset:offset + WORD_BYTES])
            execute(instruction, memory)
        except ValueError as error:
            number = offset // WORD_BYTES + 1
            raise ValueError(f"команда {number}: {error}") from error
    return memory


def address_range(text):
    """Принять включительный диапазон START:END."""
    try:
        start, end = map(int, text.split(":"))
        check_address(start)
        check_address(end)
        if start > end:
            raise ValueError("начало диапазона больше конца")
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            f"нужен диапазон START:END в пределах 0–{MEMORY_SIZE - 1}"
        ) from error
    return start, end


def dump_memory(memory, output, start, end):
    """Записать диапазон памяти в CSV."""
    with output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("address", "value"))
        writer.writerows(
            (address, memory.read(address))
            for address in range(start, end + 1)
        )


def main():
    """Запустить CLI интерпретатора."""
    parser = argparse.ArgumentParser(description="Интерпретатор УВМ")
    parser.add_argument("program", type=Path, help="машинный код")
    parser.add_argument("output", type=Path, help="выходной CSV-дамп")
    parser.add_argument("addresses", type=address_range, help="START:END")
    args = parser.parse_args()
    try:
        memory = run(args.program.read_bytes())
        dump_memory(memory, args.output, *args.addresses)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
