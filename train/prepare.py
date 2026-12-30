"""Verify V4.0 training shards and optionally restore the original byte streams."""
import argparse
from contextlib import ExitStack
import gzip
from hashlib import sha256
import json
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parent
TARGETS = {"data": "train.jsonl", "plan": "plans/train.jsonl", "packed": "packed/train.u32le"}


def require(ok, label):
    if not ok:
        raise ValueError(label)


def decoded(info):
    path = (ROOT / info["file"]).resolve()
    require(path.is_relative_to(ROOT), "Invalid input path")
    raw = path.read_bytes()
    require(len(raw) == info["bytes"] and sha256(raw).hexdigest() == info["sha256"], path)
    block = gzip.decompress(raw) if path.suffix == ".gz" else raw
    require(len(block) == info["decoded_bytes"] and sha256(block).hexdigest() == info["decoded_sha256"], path)
    return block


def check(manifest, keys, target):
    files = manifest["train"]["files"]
    sums = {k: sha256() for k in keys}
    count = tokens = motion = 0
    with ExitStack() as stack:
        outputs = {}
        if target is not None:
            for key in keys:
                outfile = target / TARGETS[key]
                outfile.parent.mkdir(exist_ok=True, parents=True)
                outputs[key] = stack.enter_context(outfile.open("xb"))
        for shard in manifest["shards"]:
            require(shard["row_start"] == count and shard["token_start"] == tokens, "Unexpected order")
            for key in keys:
                data = decoded(shard[key])
                if key == "packed":
                    require(len(data) == shard["tokens"] * 4, "Token count mismatch")
                else:
                    require(data.count(b"\n") == shard["rows"], "Row count mismatch")
                if key == "data":
                    for raw in data.splitlines():
                        item = json.loads(raw)
                        require(item["split"] == "train" and item["messages"][-1]["role"] == "assistant", item["id"])
                        motion += int(item["topic"] == "motion")
                sums[key].update(data)
                if outputs:
                    outputs[key].write(data)
            count += shard["rows"]
            tokens += shard["tokens"]
    for key in keys:
        name = TARGETS[key]
        require(sums[key].hexdigest() == files[name]["sha256"], name)
        print("SHA256 OK", name, sums[key].hexdigest())
    require(count == manifest["train"]["rows"] == 99828 and motion == 10240, "Unexpected sample count")
    require(tokens == manifest["train"]["tokens"] == 91663830, "Unexpected token count")
    print(f"OK {count} training rows, including {motion} motion rows")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--text-only", action="store_true", help="only check or restore the JSONL conversations")
    parser.add_argument("--out", type=Path, help="create a new directory containing the restored files")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "manifest.json").read_bytes())
    keys = ["data"] if args.text_only else list(TARGETS)
    if args.out is None:
        check(manifest, keys, None)
        return
    out = args.out.resolve()
    if out.exists():
        parser.error("Choose a new output directory. Existing paths are never overwritten.")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        path = Path(tmp) / "restored"
        check(manifest, keys, path)
        path.rename(out)
    print("Restored", out)


if __name__ == "__main__":
    main()
