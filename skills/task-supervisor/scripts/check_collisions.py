#!/usr/bin/env python3
"""Detect overlapping write scopes between sub-tasks in a task-supervisor manifest.

Supports:
- Write-write collision detection (default)
- Read-write collision detection (--read-write flag)
"""
import argparse
import json
import sys
from pathlib import Path, PurePosixPath
import os


def normalize_scope_entry(entry: str) -> tuple[str, bool]:
    raw = entry.strip()
    if not raw:
        raise ValueError("Scope entries must be non-empty strings")

    wildcard_dir = raw.endswith("/**")
    directory = raw.endswith("/") or wildcard_dir
    if wildcard_dir:
        raw = raw[:-3]
    normalized = str(PurePosixPath(raw.rstrip("/")))
    # Resolve symlinks if path exists
    real_path = Path(raw.rstrip("/"))
    if real_path.exists() and real_path.is_symlink():
        normalized = str(PurePosixPath(real_path.resolve()))
    # Resolve symlinks if path exists
    real_path = Path(raw.rstrip("/"))
    if real_path.exists() and real_path.is_symlink():
        normalized = str(PurePosixPath(real_path.resolve()))
    if normalized == ".":
        normalized = ""
    return normalized, directory or wildcard_dir


def glob_matches(pattern: str, path: str) -> bool:
    """Check if a path matches a glob pattern."""
    return fnmatch.fnmatch(path, pattern) or fnmatch.fnmatch(path.replace("/", os.sep), pattern)

def glob_matches(pattern: str, path: str) -> bool:
    """Check if a path matches a glob pattern."""
    return fnmatch.fnmatch(path, pattern) or fnmatch.fnmatch(path.replace("/", os.sep), pattern)

def overlaps(left: tuple[str, bool], right: tuple[str, bool]) -> tuple[bool, str]:
    left_path, left_is_dir = left
    right_path, right_is_dir = right
    # Case-insensitive comparison (macOS default)
    left_path_lower = left_path.lower()
    right_path_lower = right_path.lower()

    if left_path_lower == right_path_lower:
        return True, "same-path"
    if left_is_dir and right_path_lower.startswith(left_path_lower + "/"):
        return True, "left-contains-right"
    if right_is_dir and left_path_lower.startswith(right_path_lower + "/"):
        return True, "right-contains-left"
    return False, ""


def get_file_extension(path: str) -> str:
    """Get file extension for collision grouping."""
    if path.endswith("/") or path.endswith("/**"):
        return ""
    return path.rsplit(".", 1)[-1] if "." in path else ""

def get_file_extension(path: str) -> str:
    """Get file extension for collision grouping."""
    if path.endswith("/") or path.endswith("/**"):
        return ""
    return path.rsplit(".", 1)[-1] if "." in path else ""

def check_collisions(manifest: dict, check_read_write: bool = False) -> list[dict]:
    subtasks = manifest.get("subtasks", [])
    findings = []

    # Parse write scopes
    write_scopes = {}
    read_scopes = {}
    for st in subtasks:
        st_id = st["id"]
        write_scopes[st_id] = []
        for raw in st.get("write_scope", []):
            write_scopes[st_id].append((raw, normalize_scope_entry(raw)))
        read_scopes[st_id] = []
        for raw in st.get("read_scope", []):
            read_scopes[st_id].append((raw, normalize_scope_entry(raw)))

    st_ids = [st["id"] for st in subtasks]

    # Write-write collisions
    for i, left_id in enumerate(st_ids):
        for right_id in st_ids[i + 1:]:
            for left_raw, left_norm in write_scopes[left_id]:
                for right_raw, right_norm in write_scopes[right_id]:
                    hit, reason = overlaps(left_norm, right_norm)
                    if hit:
                        findings.append({
                            "type": "write-write",
                            "left_subtask": left_id,
                            "right_subtask": right_id,
                            "left_scope": left_raw,
                            "right_scope": right_raw,
                            "reason": reason,
                            "confidence": "high" if reason == "same-path" else "medium"
                        })

    # Read-write collisions
    if check_read_write:
        for i, left_id in enumerate(st_ids):
            for right_id in st_ids[i + 1:]:
                # left writes, right reads
                for left_raw, left_norm in write_scopes[left_id]:
                    for right_raw, right_norm in read_scopes[right_id]:
                        hit, reason = overlaps(left_norm, right_norm)
                        if hit:
                            findings.append({
                                "type": "read-write",
                                "writer": left_id,
                                "reader": right_id,
                                "write_scope": left_raw,
                                "read_scope": right_raw,
                                "reason": reason,
                            "confidence": "high" if reason == "same-path" else "medium"
                            })
                # right writes, left reads
                for right_raw, right_norm in write_scopes[right_id]:
                    for left_raw, left_norm in read_scopes[left_id]:
                        hit, reason = overlaps(right_norm, left_norm)
                        if hit:
                            findings.append({
                                "type": "read-write",
                                "writer": right_id,
                                "reader": left_id,
                                "write_scope": right_raw,
                                "read_scope": left_raw,
                                "reason": reason,
                            "confidence": "high" if reason == "same-path" else "medium"
                            })

    return findings


def main():
    parser = argparse.ArgumentParser(description="Detect overlapping write scopes between sub-tasks.")
    parser.add_argument("manifest", help="Path to manifest JSON file")
    parser.add_argument("--read-write", action="store_true", help="Also detect read-write collisions")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    with open(args.manifest, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    findings = check_collisions(manifest, check_read_write=args.read_write)

    if args.json:
        json.dump(findings, sys.stdout, indent=2)
        sys.stdout.write("\n")
    else:
        if findings:
            ww = [f for f in findings if f["type"] == "write-write"]
            rw = [f for f in findings if f["type"] == "read-write"]
            print(f"Found {len(findings)} collision(s):")
            for f in ww:
                print(f"  [write-write] {f['left_subtask']} ({f['left_scope']}) <-> {f['right_subtask']} ({f['right_scope']}): {f['reason']}")
            for f in rw:
                print(f"  [read-write]  {f['writer']} writes ({f['write_scope']}) -> {f['reader']} reads ({f['read_scope']}): {f['reason']}")
        else:
            print("No collisions detected.")

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, json.JSONDecodeError, FileNotFoundError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
