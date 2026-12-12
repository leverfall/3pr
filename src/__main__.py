"""Общий вход для скриптов запуска."""

import argparse
import sys

from . import assembler, interpreter


def main():
    """Выбрать ассемблер или интерпретатор."""
    parser = argparse.ArgumentParser(prog="uvm")
    parser.add_argument("command", choices=("assemble", "run"))
    parser.add_argument("arguments", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    sys.argv[1:] = args.arguments
    command = (
        assembler.main if args.command == "assemble" else interpreter.main
    )
    command()


if __name__ == "__main__":
    main()
