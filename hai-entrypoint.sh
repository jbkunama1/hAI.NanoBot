#!/bin/sh
# Erzeugt config.json aus ENV und startet dann den Upstream-Entrypoint.
set -e

HOME_DIR=/home/nanobot/.nanobot
mkdir -p "$HOME_DIR"
chown 1000:1000 "$HOME_DIR"

setpriv --reuid=1000 --regid=1000 --clear-groups python /usr/local/bin/hai-config.py

exec entrypoint.sh "$@"
