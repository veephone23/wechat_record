#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".heic", ".webp"}
VIDEO_EXTS = {".mp4", ".mov", ".avi", ".mkv", ".3gp", ".m4v"}
MEDIA_EXTS = IMAGE_EXTS | VIDEO_EXTS


@dataclass
class MediaMeta:
    sender: str
    sent_at: Optional[datetime] = None


def parse_datetime(value: str) -> Optional[datetime]:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def load_mapping(mapping_path: Path) -> Dict[str, MediaMeta]:
    if not mapping_path.exists():
        raise FileNotFoundError(f"mapping file not found: {mapping_path}")

    data: Dict[str, MediaMeta] = {}
    suffix = mapping_path.suffix.lower()

    if suffix == ".csv":
        with mapping_path.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                file_name = (row.get("file_name") or "").strip()
                sender = (row.get("sender") or "").strip()
                sent_at = parse_datetime((row.get("sent_at") or "").strip())
                if file_name and sender:
                    data[file_name] = MediaMeta(sender=sender, sent_at=sent_at)
    elif suffix == ".json":
        records = json.loads(mapping_path.read_text(encoding="utf-8"))
        if not isinstance(records, list):
            raise ValueError("JSON mapping must be a list")
        for row in records:
            if not isinstance(row, dict):
                continue
            file_name = str(row.get("file_name", "")).strip()
            sender = str(row.get("sender", "")).strip()
            sent_at = parse_datetime(str(row.get("sent_at", "")).strip())
            if file_name and sender:
                data[file_name] = MediaMeta(sender=sender, sent_at=sent_at)
    else:
        raise ValueError("mapping must be CSV or JSON")

    return data


def safe_sender_name(sender: str) -> str:
    invalid = '<>:"/\\|?*'
    name = sender
    for ch in invalid:
        name = name.replace(ch, "_")
    return name.strip() or "未知发送人"


def main() -> None:
    parser = argparse.ArgumentParser(description="Export WeChat media and rename by sender")
    parser.add_argument("--media-dir", required=True, type=Path)
    parser.add_argument("--mapping", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--mode", choices=["copy", "move"], default="copy")
    parser.add_argument("--include-unknown", action="store_true")
    args = parser.parse_args()

    if not args.media_dir.exists() or not args.media_dir.is_dir():
        raise NotADirectoryError(f"media directory not found: {args.media_dir}")

    mapping = load_mapping(args.mapping)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    counters: Dict[str, int] = {}
    exported = 0
    skipped = 0

    for src in args.media_dir.rglob("*"):
        if not src.is_file() or src.suffix.lower() not in MEDIA_EXTS:
            continue

        meta = mapping.get(src.name)
        if meta is None:
            if not args.include_unknown:
                skipped += 1
                continue
            meta = MediaMeta(sender="未知发送人", sent_at=None)

        sender_dir = args.output_dir / safe_sender_name(meta.sender)
        sender_dir.mkdir(parents=True, exist_ok=True)

        ts = meta.sent_at.strftime("%Y%m%d_%H%M%S") if meta.sent_at else datetime.fromtimestamp(src.stat().st_mtime).strftime("%Y%m%d_%H%M%S")

        key = f"{meta.sender}|{ts}"
        counters[key] = counters.get(key, 0) + 1
        seq = counters[key]

        dst_name = f"{safe_sender_name(meta.sender)}_{ts}_{seq:03d}{src.suffix.lower()}"
        dst = sender_dir / dst_name

        if args.mode == "copy":
            shutil.copy2(src, dst)
        else:
            shutil.move(src, dst)
        exported += 1

    print(f"Done. Exported: {exported}, Skipped(no mapping): {skipped}")


if __name__ == "__main__":
    main()
