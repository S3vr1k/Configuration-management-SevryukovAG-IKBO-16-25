#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

case "${1:-}" in
  assemble)
    shift
    exec python3 -m src.assembler "$@"
    ;;
  test)
    shift
    exec python3 -m unittest discover -s tests -v "$@"
    ;;
  *)
    echo "Использование: $0 {assemble|test} [аргументы]" >&2
    exit 2
    ;;
esac
