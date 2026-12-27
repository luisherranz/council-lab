#!/bin/sh
# Runs after every shell command of every session, so it starts Python only for a result that carries the mark of `chat wait`.
event=$(cat)
case "$event" in
  *'[council-wait '*) printf '%s' "$event" | python3 "$(dirname "$0")/../bin/council" hook ;;
esac
