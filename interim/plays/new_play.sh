#!/bin/bash
# new_play.sh <scenario-id> <play-name>: make a run directory with a `play` wrapper the solver calls.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
sid="$1"; name="$2"; run="$HERE/runs/$name"
mkdir -p "$run"
cat > "$run/play" <<WRAP
#!/bin/bash
# play <tool> ['<json args>']  -- one tool call of this run
exec python3 -I "$HERE/referee.py" "$HERE/kits/$sid" "$run" "\$@"
WRAP
chmod +x "$run/play"
cp "$HERE/kits/$sid/world.md" "$run/world.md"
cp "$HERE/kits/$sid/catalogue.md" "$run/failure-modes.md"
echo "$run"
