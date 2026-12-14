#!/bin/sh
set -eu
if ! command -v uv >/dev/null 2>&1; then
    echo 'Install uv first: https://docs.astral.sh/uv/getting-started/installation/' >&2
    exit 127
fi
case "$0" in
    */*) script="${0%/*}/src/manage.py" ;;
    *)   script=./src/manage.py ;;
esac
exec uv run --no-project "$script" setup "$@"
