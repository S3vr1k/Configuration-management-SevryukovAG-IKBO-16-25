#!/usr/bin/env bash
project_dir=$(cd -- "$(dirname -- "$0")" && pwd) || exit 1

if [[ -x "$project_dir/.venv/bin/python" ]]; then
    exec "$project_dir/.venv/bin/python" "$project_dir/src/main.py" "$@"
fi

exec python3 "$project_dir/src/main.py" "$@"
