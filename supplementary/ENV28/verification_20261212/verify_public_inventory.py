"""Verify the original 96-file public synchronization inventory against checkout bytes."""
import hashlib
import json
from pathlib import Path


def main():
    here = Path(__file__).resolve().parent
    root = here.parents[2]
    inventory = json.loads((here / "PUBLIC_SNAPSHOT_INVENTORY.json").read_text())
    if len(inventory) != 96 or len({x["path"] for x in inventory}) != 96:
        raise SystemExit("Invalid inventory length or duplicate path")
    for item in inventory:
        rel = Path(item["path"])
        if rel.is_absolute() or ".." in rel.parts:
            raise SystemExit(f"Invalid path: {rel}")
        data = (root / rel).read_bytes()
        git_bytes = b"blob " + str(len(data)).encode("ascii") + b"\0" + data
        if (len(data) != item["size"]
            or hashlib.sha256(data).hexdigest() != item["sha256"]
            or hashlib.sha1(git_bytes).hexdigest() != item["git_sha"]):
            raise SystemExit(f"Public snapshot mismatch: {rel}")
    print("PASS: 96/96 original public payloads match size, SHA-256 and Git blob SHA-1")


if __name__ == "__main__":
    main()
