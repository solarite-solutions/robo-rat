#!/bin/bash
#
# pipeline.command
# Combined DJ prep pipeline — runs all 6 steps in order.
# Stops immediately on any error.
#
# Usage:
#   chmod +x pipeline.command
#   ./pipeline.command
# (or double-click in Finder)

set -euo pipefail

TEMP_DIR="$HOME/Desktop/temp"
USB_VOLUME="/Volumes/djs_stick"
PROC_DIR="$HOME/Desktop/proc"

step() {
    echo ""
    echo "=========================================="
    echo "  STEP $1: $2"
    echo "=========================================="
}

# ------------------------------------------------------------------
step 1 "Convert FLAC -> AIFF"
# ------------------------------------------------------------------
cd "$TEMP_DIR"
shopt -s nullglob
flac_files=( *.flac )
if (( ${#flac_files[@]} == 0 )); then
    echo "No .flac files found in $TEMP_DIR — skipping conversion."
else
    for f in "${flac_files[@]}"; do
        echo "  Converting: $f"
        ffmpeg -y -hide_banner -loglevel error \
            -i "$f" \
            -map 0 -c:a pcm_s24be -c:v copy \
            -map_metadata 0 -write_id3v2 1 \
            "${f%.flac}.aiff" \
            && rm "$f"
    done
fi
shopt -u nullglob

# ------------------------------------------------------------------
step 2 "Analyze in Mixed In Key 11"
# ------------------------------------------------------------------
MIK_DIR="$HOME/Library/Application Support/Mixedinkey"
MIK_IDLE_SECONDS=18   # how long MIK's DB must be untouched before we call it done

find "$TEMP_DIR" -type f \
    \( -name "*.flac" -o -name "*.mp3" -o -name "*.wav" -o -name "*.aiff" -o -name "*.m4a" \) \
    -exec open -a "Mixed In Key 11" {} +

echo "  Waiting for MIK to start..."
sleep 20

echo "  Watching MIK DB for activity (idle threshold: ${MIK_IDLE_SECONDS}s)..."
while true; do
    recent=$(find "$MIK_DIR" -type f -newermt "${MIK_IDLE_SECONDS} seconds ago" 2>/dev/null | wc -l | tr -d ' ')
    if [ "$recent" -eq 0 ]; then
        echo "  MIK has been idle for ${MIK_IDLE_SECONDS}s — analysis complete."
        break
    fi
    sleep 5
done

osascript -e 'quit app "Mixed In Key 11"'

# ------------------------------------------------------------------
step 3 "Delete Mixed In Key database"
# ------------------------------------------------------------------
rm -f ~/Library/Application\ Support/Mixedinkey/Collection11.mikdb
rm -f ~/Library/Application\ Support/Mixedinkey/Collection11.mikdb-shm
rm -f ~/Library/Application\ Support/Mixedinkey/Collection11.mikdb-wal

# ------------------------------------------------------------------
step 4 "Blank hotcue names"
# ------------------------------------------------------------------
python3 ~/Desktop/blank_cue_names.py ~/Desktop/temp

# ------------------------------------------------------------------
step 5 "djay Pro export + One Library consolidation"
# ------------------------------------------------------------------
USB_IDLE_SECONDS=20   # how long the stick must be untouched before we call export done

open -a "djay Pro"

cliclick w:3777
cliclick c:794,590
cliclick c:157,461

# Drag files in, select all, analyze (built-in 35s wait at the end of this line)
cliclick dd:84,465 w:300 dm:180,448 w:100 dm:240,440 w:100 dm:286,430 w:500 du:286,430 \
    w:1000 c:597,418 w:200 kd:cmd t:a ku:cmd w:200 rc:597,418 w:200 c:669,446 w:35000

# Open the export menu
cliclick rc:291,430
cliclick m:402,550
cliclick w:500

# Trigger the USB export
cliclick c:532,546

# --- Smart wait: poll USB stick until export finishes ---
echo "  Waiting for djay Pro to start exporting to $USB_VOLUME..."
sleep 10
echo "  Watching $USB_VOLUME for activity (idle threshold: ${USB_IDLE_SECONDS}s)..."
while true; do
    recent=$(find "$USB_VOLUME" -type f -newermt "${USB_IDLE_SECONDS} seconds ago" 2>/dev/null | wc -l | tr -d ' ')
    if [ "$recent" -eq 0 ]; then
        echo "  USB stick has been idle for ${USB_IDLE_SECONDS}s — export complete."
        break
    fi
    sleep 5
done
# Flush any pending writes to the stick
sync
# --- end smart wait ---

# Close the export dialog / final UI click
cliclick c:163,506
osascript -e 'quit app "djay Pro"'

mkdir -p "$PROC_DIR"

rsync -av \
    --exclude='$RECYCLE.BIN' \
    --exclude='System Volume Information' \
    --exclude='.*' \
    "$USB_VOLUME/" "$PROC_DIR/" \
    && [ "$(ls -A "$PROC_DIR")" ] \
    && find "$USB_VOLUME" -mindepth 1 -delete \
    && ( cd "$PROC_DIR" \
         && zip -0 -r "One Library.zip" Contents PIONEER -x "*.DS_Store" \
         && find . -mindepth 1 ! -name "One Library.zip" -exec rm -rf {} + ) \
    && echo "All done"

# ------------------------------------------------------------------
step 6 "Empty temp folder"
# ------------------------------------------------------------------
if [ -d "$TEMP_DIR" ]; then
    find "$TEMP_DIR" -mindepth 1 -delete
    echo "  $TEMP_DIR is now empty."
else
    echo "  $TEMP_DIR doesn't exist — nothing to clean."
fi

# ------------------------------------------------------------------
step 7 "Send One Library.zip back to jaguar"
# ------------------------------------------------------------------
rsync -av "$PROC_DIR/One Library.zip" devbob@192.168.1.167:~/USB-Queue/fulfil/
echo "  One Library.zip sent to jaguar."

# ------------------------------------------------------------------
step 8 "Run init.command"
# ------------------------------------------------------------------
open ~/Desktop/init.command
echo "  init.command launched."

echo ""
echo "=========================================="
echo "  Pipeline complete."
echo "=========================================="
