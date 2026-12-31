#!/bin/sh
# Prints the PNG files of a directory as text, so that the build log shows what the keyboard looks like.
for f in "$1"/*.png; do
  base64 < "$f" | tr -d '\n' | fold -w 4000 | sed "s|^|PNG $(basename "$f" .png) |"
  echo
done
