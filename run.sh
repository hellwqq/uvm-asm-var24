#!/bin/sh
# Скрипт запуска: ./run.sh test | asm <src> <out> [-t]
set -e
cd "$(dirname "$0")"
PY=${PYTHON:-python3}

case "$1" in
  test) $PY -m unittest discover -s tests -v ;;
  asm)  shift; $PY -m src.assembler "$@" ;;
  *)    echo "Использование: ./run.sh test | asm <src> <out> [-t]" ;;
esac
