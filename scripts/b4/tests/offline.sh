#!/bin/sh
set -eu
cd "$(dirname "$0")/../../.."
exec /usr/bin/timeout --kill-after=2s 30s /usr/bin/python3 -I -B scripts/b4/tests/host_checks.py
