#!/bin/sh
set -eu
: "${SIMPLE_PROJECT_ROOT:?Set the absolute path to a Simple release/1.0.0 checkout}"
cd "$(dirname "$0")/../.."
entry=tools/remote/main.spl
exec "${SIMPLE:-simple}" native-build --source "$entry" --entry "$entry" --output "${1:-remote}"
