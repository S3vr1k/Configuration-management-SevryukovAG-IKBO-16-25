#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

show_execution() {
  local name="$1"
  printf '\n%s\n' "$name"
  python3 -m src.assembler "examples/$name.asm" "output/$name.bin"
  python3 -m src.interpreter "output/$name.bin" "output/$name.xml" \
    --range "$2" "$3"
  cat "output/$name.xml"
  printf '\n'
}

case "${1:-}" in
  assemble)
    shift
    exec python3 -m src.assembler "$@"
    ;;
  interpret)
    shift
    exec python3 -m src.interpreter "$@"
    ;;
  demo)
    mkdir -p output
    python3 -m src.assembler examples/specification.asm \
      output/specification.bin --test
    show_execution copy_array 20 22
    show_execution bitwise_not 30 33
    for name in vector_small vector_bounds vector_masks; do
      show_execution "$name" 200 206
    done
    ;;
  test)
    shift
    exec python3 -m unittest discover -s tests -v "$@"
    ;;
  *)
    echo "Использование: $0 {assemble|interpret|demo|test} [аргументы]" >&2
    exit 2
    ;;
esac
