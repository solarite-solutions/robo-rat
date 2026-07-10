import time, zipfile, logging
from pathlib import Path
from datetime import datetime

BASE   = Path.home() / "USB-Queue"
INBOX  = BASE / "inbox"
OUTBOX = BASE / "outbox"

POLL_SECS  = 10     # how often to check the folder
QUIET_SECS = 15     # wait this long with no new files before zipping

logging.basicConfig(
    filename=BASE / "service.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

for d in [INBOX, OUTBOX]:
    d.mkdir(parents=True, exist_ok=True)

def folder_state():
    """Snapshot of inbox/ — (file_count, total_size, latest_mtime)."""
    flacs = list(INBOX.glob("*.flac"))
    if not flacs:
        return (0, 0, 0)
    return (
        len(flacs),
        sum(f.stat().st_size for f in flacs),
        max(f.stat().st_mtime for f in flacs)
    )

def zip_batch():
    """Zip all FLACs in inbox/ into outbox/, then remove originals."""
    flacs = sorted(INBOX.glob("*.flac"))
    if not flacs:
        return

    stamp    = datetime.now().strftime("%Y%m%d_%H%M%S")
    zip_path = OUTBOX / f"batch_{stamp}.zip"

    logging.info(f"Zipping {len(flacs)} files -> {zip_path.name}")

    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_STORED) as z:
        for f in flacs:
            z.write(f, f.name)

    for f in flacs:
        f.unlink()

    logging.info(f"Done: {zip_path.name} ({zip_path.stat().st_size / 1e6:.1f} MB)")

def main():
    logging.info("USB-Queue service started")
    last_state  = (0, 0, 0)
    quiet_since = None

    while True:
        state = folder_state()

        if state[0] == 0:
            quiet_since = None
        elif state != last_state:
            logging.info(f"Activity: {state[0]} files, {state[1]/1e6:.1f} MB")
            quiet_since = time.time()
        else:
            if quiet_since and (time.time() - quiet_since) >= QUIET_SECS:
                zip_batch()
                quiet_since = None

        last_state = state
        time.sleep(POLL_SECS)

if __name__ == "__main__":
    main()
