#!/bin/sh
# Скрипт запуска:
#   ./run.sh test                         - тесты
#   ./run.sh asm <src.asm> <out.bin> [-t] - ассемблер
#   ./run.sh vm <prog.bin> <dump.json> <START:END> - интерпретатор
#   ./run.sh demo                         - собрать и выполнить примеры
set -e
cd "$(dirname "$0")"
PY=${PYTHON:-python3}

demo() {
  mkdir -p build
  while read -r name range; do
    $PY -m src.assembler "programs/$name.asm" "build/$name.bin"
    $PY -m src.interpreter "build/$name.bin" "build/$name.json" "$range"
  done < programs/demo.txt
}

case "$1" in
  test) $PY -m unittest discover -s tests -v ;;
  asm)  shift; $PY -m src.assembler "$@" ;;
  vm)   shift; $PY -m src.interpreter "$@" ;;
  demo) demo ;;
  *)    sed -n '2,6p' "$0" ;;
esac
