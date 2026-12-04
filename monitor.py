"""A deliberately limited, read-only monitor for manually approved bounty sources."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
STATE_PATH = DATA / "state.json"
QUEUE_PATH = DATA / "review-queue.json"
USER_AGENT = "CompliantBountyMonitor/1.0 (+read-only; no authentication)"


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def approved(source: dict) -> bool:
    return bool(source.get("enabled")) and bool(source.get("manual_review_required")) and bool(source.get("policy_url"))


def fetch(url: str) -> tuple[str, str]:
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml"})
    with urlopen(request, timeout=20) as response:  # nosec B310 - URLs are user-reviewed configuration
        body = response.read(1_000_000)
        return response.geturl(), hashlib.sha256(body).hexdigest()


def run(sources: list[dict], dry_run: bool) -> tuple[list[dict], list[str]]:
    previous = load_json(STATE_PATH) if STATE_PATH.exists() else {"sources": {}}
    current = dict(previous.get("sources", {}))
    queue: list[dict] = []
    errors: list[str] = []
    now = datetime.now(timezone.utc).isoformat()

    for source in sources:
        if not approved(source):
            continue
        try:
            final_url, digest = fetch(source["url"])
        except (HTTPError, URLError, TimeoutError, ValueError) as exc:
            errors.append(f"{source.get('id', 'unknown')}: {exc}")
            continue

        old = current.get(source["id"])
        record = {"url": final_url, "digest": digest, "checked_at": now}
        current[source["id"]] = record
        if old and old.get("digest") != digest:
            queue.append({
                "source_id": source["id"],
                "name": source["name"],
                "url": final_url,
                "detected_at": now,
                "action": "Review the official page manually. Do not test a target or submit anything from this alert.",
            })

    if not dry_run:
        DATA.mkdir(exist_ok=True)
        STATE_PATH.write_text(json.dumps({"sources": current}, indent=2) + "\n", encoding="utf-8")
        QUEUE_PATH.write_text(json.dumps({"items": queue}, indent=2) + "\n", encoding="utf-8")
    return queue, errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only, approved-source bounty monitor")
    parser.add_argument("--sources", type=Path, default=ROOT / "sources.json")
    parser.add_argument("--dry-run", action="store_true", help="Do not write state or queue files")
    args = parser.parse_args()
    config = load_json(args.sources)
    queue, errors = run(config.get("sources", []), args.dry_run)
    print(json.dumps({"review_items": len(queue), "errors": errors, "dry_run": args.dry_run}))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
