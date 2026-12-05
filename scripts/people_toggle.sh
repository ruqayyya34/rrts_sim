#!/usr/bin/env bash
set -euo pipefail

SOURCE="$HOME/rrts_ws/src/rrts_simulation/worlds/hospital_world.sdf"
WORLD_DIR="$HOME/rrts_ws/install/rrts_simulation/share/rrts_simulation/worlds"
WORLD="$WORLD_DIR/hospital_world.sdf"
BACKUP="$WORLD_DIR/hospital_world.sdf.with_people"

if [[ ! -f "$SOURCE" || ! -f "$WORLD" ]]; then
    echo "Error: Source or installed world file not found."
    exit 1
fi

if [[ ! -f "$BACKUP" ]]; then
    cp "$WORLD" "$BACKUP"
fi

case "${1:-}" in
    hide)
        python3 - "$SOURCE" "$WORLD" <<'PY'
import re
import sys
from pathlib import Path

source = Path(sys.argv[1])
target = Path(sys.argv[2])
text = source.read_text()

for i in range(1, 6):
    name = f"hami_pedestrian_{i}"
    pattern = r'<actor\b(?=[^>]*\bname="' + re.escape(name) + r'")[^>]*>.*?</actor\s*>'
    text, count = re.subn(pattern, '', text, count=1, flags=re.DOTALL)
    if count != 1:
        raise SystemExit(f"لم أستطع العثور على تعريف واحد للشخص: {name}")

target.write_text(text)
print("World prepared without the five pedestrians.")
print("Their original definitions and coordinates remain preserved in the source file.")
PY
        ;;
    show)
        cp "$BACKUP" "$WORLD"
        echo "World restored with the original pedestrians and coordinates."
        ;;
    *)
        echo "Usage:"
        echo "  $0 hide   Hide pedestrians in the next simulation launch"
        echo "  $0 show   Restore pedestrians in the next simulation launch"
        exit 1
        ;;
esac
