"""Check prompt identity and response structure offline. Does not grade answers."""
import argparse
import csv
import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent


def require(test, label):
    if not test:
        raise ValueError(label)


def rows(path):
    with path.open(encoding="utf-8-sig") as src:
        for i, line in enumerate(src, 1):
            item = json.loads(line)
            require(isinstance(item, dict) and isinstance(item.get("id"), str), f"{path.name} line {i}")
            yield item


def verify_prompts():
    path = BASE / "prompts.jsonl"
    meta = json.loads((BASE / "manifest.json").read_bytes())
    require(hashlib.sha256(path.read_bytes()).hexdigest() == meta["prompts_sha256"], "Prompt hash mismatch")
    bank = {}
    with (BASE / "index.csv").open(encoding="utf-8-sig", newline="") as src:
        index = list(csv.DictReader(src))
    for prompt, item, empty in zip(rows(path), index, rows(BASE / "answers.template.jsonl"), strict=True):
        key = prompt["id"]
        require(key == item["id"] == empty["id"] and key not in bank, key)
        require(empty == dict(id=key, answer="", closed=False, finish_reason="unanswered"), key)
        require(set(prompt) == {"id", "kind", "messages", "max_final_tokens"}, key)
        require(prompt["kind"] == item["kind"] and prompt["max_final_tokens"] == int(item["max_final_tokens"]), key)
        messages = prompt["messages"]
        require(len(messages) == 1 and set(messages[0]) == {"role", "content"}, key)
        require(messages[0]["role"] == "user" and messages[0]["content"].strip(), key)
        pair = f"C{int(key[1:]) - 420:04d}" if item["kind"] == "swap" else key
        require(item["question_id"] == pair, key)
        bank[key] = prompt
    present = Counter(p["kind"] for p in bank.values())
    require(present == meta["counts"] and len(bank) == meta["requests"] == 1972, "Unexpected request counts")
    require(len(set(k["question_id"] for k in index)) == meta["question_ids"] == 1552, "Question count mismatch")
    require(len(set(p["messages"][0]["content"] for p in bank.values())) == 1971, "Prompt text count mismatch")
    require(bank["C0670"]["messages"] == bank["C0717"]["messages"], "Original duplicate missing")
    print("OK 1972 requests, 1552 question IDs, 1812 main, 160 specialist")
    return bank


def verify_answers(path, bank, use_margin):
    seen = set()
    stats = Counter()
    fields = {"id", "closed", "answer", "finish_reason", "thinking_tokens", "final_tokens", "margin_A_minus_B"}
    for item in rows(path):
        key = item["id"]
        require(key in bank and key not in seen, f"Unknown or duplicate answer ID {key}")
        seen.add(key)
        require(set(item) <= fields, f"Unexpected fields at {key}")
        reason = item.get("finish_reason")
        require(reason in {"stop", "length", "think_limit", "early_end", "nested", "invalid", "error"}, key)
        require(type(item.get("closed")) is bool and type(item.get("answer")) is str, key)
        require(len(item["answer"]) <= 65536 and not re.search(r"</?think(?:\s[^>]*)?>", item["answer"], re.I), key)
        for name, cap in (("thinking_tokens", 32768), ("final_tokens", bank[key]["max_final_tokens"])):
            if name in item:
                require(type(item[name]) is int and 0 <= item[name] <= cap, f"{name} out of range at {key}")
        final = item["closed"] and reason in {"stop", "length"}
        if use_margin and final and bank[key]["kind"] in {"choice", "swap"}:
            margin = item.get("margin_A_minus_B")
            require(type(margin) in (float, int) and math.isfinite(margin), f"Missing A/B margin at {key}")
        stats[reason if final else "no_final"] += 1
        stats["blank"] += int(not item["answer"].strip())
    require(seen == set(bank), f"Missing {len(bank) - len(seen)} responses")
    print("Response format OK. No accuracy computed.", dict(stats))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--answers", type=Path)
    parser.add_argument("--margin", action="store_true")
    args = parser.parse_args()
    bank = verify_prompts()
    if args.answers:
        verify_answers(args.answers, bank, args.margin)
