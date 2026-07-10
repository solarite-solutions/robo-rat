import subprocess, time, logging, shutil
from pathlib import Path

BASE      = Path.home() / "USB-Queue"
OUTBOX    = BASE / "outbox"
SENT      = BASE / "sent"
POLL_SECS = 15

# load config from service.env in the same dir as this script
ENV_FILE = Path(__file__).parent / "service.env"

def load_env():
    config = {}
    if not ENV_FILE.exists():
        raise SystemExit(
            f"Config file missing: {ENV_FILE}\n"
            f"Create service.env with MAC_USER, MAC_HOST, MAC_DEST."
        )
    for line in ENV_FILE.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            config[k.strip()] = v.strip().strip('"').strip("'")
    return config

cfg = load_env()
MAC_USER = cfg["MAC_USER"]
MAC_HOST = cfg["MAC_HOST"]
MAC_DEST = cfg["MAC_DEST"]

logging.basicConfig(
    filename=BASE / "sender.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

SENT.mkdir(parents=True, exist_ok=True)

def send(zip_path):
    """rsync one zip to the Mac mini. Returns True on success."""
    logging.info(f"Sending: {zip_path.name}")
    result = subprocess.run([
        "rsync", "-av", "--progress",
        str(zip_path),
        f"{MAC_USER}@{MAC_HOST}:{MAC_DEST}"
    ], capture_output=True, text=True)

    if result.returncode == 0:
        shutil.move(str(zip_path), SENT / zip_path.name)
        logging.info(f"Delivered: {zip_path.name}")
        return True
    logging.error(f"Send failed for {zip_path.name}: {result.stderr.strip()}")
    return False

def main():
    logging.info(f"Sender started (target: {MAC_USER}@{MAC_HOST})")
    while True:
        zips = sorted(OUTBOX.glob("*.zip"))
        if zips:
            send(zips[0])
        time.sleep(POLL_SECS)

if __name__ == "__main__":
    main()
