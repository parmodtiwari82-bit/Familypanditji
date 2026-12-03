#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TEMP_JS="$(mktemp --suffix=.js)"
trap 'rm -f "$TEMP_JS"' EXIT

python - "$ROOT/index.html" "$TEMP_JS" <<'PY'
from html.parser import HTMLParser
from pathlib import Path
import sys

source, destination = map(Path, sys.argv[1:])

class ScriptExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.collecting = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "script":
            self.collecting = not any(key.lower() == "src" for key, _ in attrs)

    def handle_endtag(self, tag):
        if tag.lower() == "script":
            self.collecting = False

    def handle_data(self, data):
        if self.collecting:
            self.parts.append(data)

parser = ScriptExtractor()
parser.feed(source.read_text(encoding="utf-8"))
javascript = "\n".join(parser.parts)
destination.write_text(javascript, encoding="utf-8")
print(f"Extracted {len(javascript)} characters of inline JavaScript.")
PY

if [[ -s "$TEMP_JS" ]]; then
  node --check "$TEMP_JS"
  echo "Inline JavaScript syntax check passed."
else
  echo "No inline JavaScript; checking the deferred application bundle instead."
fi

if [[ -f "$ROOT/app.js" ]]; then
  node --check "$ROOT/app.js"
  echo "External app.js syntax check passed."
elif [[ ! -s "$TEMP_JS" ]]; then
  echo "No inline JavaScript or app.js bundle found." >&2
  exit 1
fi
