import time, zipfile, shutil, logging, subprocess
from pathlib import Path

DESKTOP    = Path.home() / "Desktop"
INBOX      = DESKTOP / "inbox"        # zips arrive here from jaguar
TEMP       = DESKTOP / "temp"         # unzipped FLACs land here
FAILED     = DESKTOP / "_failed"      # corrupt zips
LOCK_FILE  = DESKTOP / ".watcher.lock"
LOG_FILE   = DESKTOP / "watcher.log"
POLL_SECS  = 5    # how often to check for new zips and temp/ status
WAIT_SECS  = 3    # check transfer is complete (size stable for N seconds)

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

for d in [INBOX, TEMP, FAILED]:
    d.mkdir(parents=True, exist_ok=True)

def transfer_done(path):
    """Return True if file size hasn't changed in WAIT_SECS — i.e. rsync finished."""
    s1 = path.stat().st_size
    time.sleep(WAIT_SECS)
    return path.exists() and path.stat().st_size == s1

def temp_is_clear():
    """True if there are no FLACs left in temp/ — previous batch fully processed."""
    return not any(TEMP.glob("*.flac"))

def validate_zip(path):
    """Return True if the zip is intact."""
    try:
        with zipfile.ZipFile(path, 'r') as z:
            return z.testzip() is None
    except zipfile.BadZipFile:
        return False

def process(zip_path):
    """Move zip to temp/, unzip, delete zip — leaves only FLACs in temp/."""
    logging.info(f"Processing: {zip_path.name}")
    moved = TEMP / zip_path.name
    shutil.move(str(zip_path), moved)
    try:
        with zipfile.ZipFile(moved, 'r') as z:
            # extract only .flac files, flat (no subfolders)
            for member in z.namelist():
                if member.lower().endswith(".flac"):
                    target = TEMP / Path(member).name
                    with z.open(member) as src, open(target, "wb") as dst:
                        shutil.copyfileobj(src, dst)
        moved.unlink()                      # remove the zip; only FLACs remain
        flac_count = len(list(TEMP.glob("*.flac")))
        logging.info(f"Unzipped {flac_count} FLACs into temp/ from {zip_path.name}")
        subprocess.Popen(["bash", str(DESKTOP / "pipeline.command")])
        logging.info("Launched pipeline.command")
    except Exception as e:
        logging.error(f"Failed to unzip {zip_path.name}: {e}")
        if moved.exists():
            shutil.move(str(moved), FAILED / zip_path.name)

def main():
    logging.info("Watcher started")
    while True:
        if LOCK_FILE.exists():
            time.sleep(POLL_SECS)
            continue

        # don't start next batch until previous FLACs are cleared from temp/
        if not temp_is_clear():
            time.sleep(POLL_SECS)
            continue

        zips = sorted(INBOX.glob("*.zip"))
        if not zips:
            time.sleep(POLL_SECS)
            continue

        zip_path = zips[0]

        if not transfer_done(zip_path):
            continue

        if not validate_zip(zip_path):
            logging.error(f"Corrupt zip: {zip_path.name}")
            shutil.move(str(zip_path), FAILED / zip_path.name)
            continue

        LOCK_FILE.touch()
        try:
            process(zip_path)
        finally:
            LOCK_FILE.unlink(missing_ok=True)

        time.sleep(POLL_SECS)

if __name__ == "__main__":
    main()
