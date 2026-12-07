#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

backend_pid=""

cleanup() {
    if [[ -n "$backend_pid" ]] && kill -0 "$backend_pid" 2>/dev/null; then
        kill "$backend_pid" 2>/dev/null || true
        wait "$backend_pid" 2>/dev/null || true
    fi
}
trap cleanup EXIT INT TERM

uv run --with-requirements requirements.txt \
    --with-requirements frontend/requirements.txt \
    bash -c 'cd src && export PYTHONPATH="$PWD/.."; exec uvicorn main:app --no-use-colors' \
    >"${TMPDIR:-/tmp}/text2sql-backend.log" 2>&1 &
backend_pid=$!

wait_for_backend() {
    for _ in {1..30}; do
        if ! kill -0 "$backend_pid" 2>/dev/null; then
            echo "Backend failed to start. See ${TMPDIR:-/tmp}/text2sql-backend.log" >&2
            cat "${TMPDIR:-/tmp}/text2sql-backend.log" >&2
            exit 1
        fi
        if curl --silent --fail http://127.0.0.1:8000/ >/dev/null; then
            return 0
        fi
        sleep 1
    done
    echo "Backend did not become ready at http://127.0.0.1:8000/." >&2
    cat "${TMPDIR:-/tmp}/text2sql-backend.log" >&2
    exit 1
}

wait_for_backend

uv run --with-requirements requirements.txt \
    --with-requirements frontend/requirements.txt \
    streamlit run frontend/app.py
