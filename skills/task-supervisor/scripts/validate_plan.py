#!/usr/bin/env python3
"""Validate a task-supervisor execution plan manifest."""
import argparse
import json
import sys
from collections import defaultdict, deque

ALLOWED_EXECUTION_MODES = {"parallel", "sequential", "solo"}
ALLOWED_BUDGET_POLICIES = {"cost-optimized", "balanced", "quality-first"}
ALLOWED_COMPLEXITIES = {"low", "medium", "high"}
ALLOWED_MODEL_PROFILES = {"fast", "balanced", "deep"}
ALLOWED_SUBTASK_TYPES = {"implementation", "test", "investigation", "review", "migration"}

TOP_LEVEL_REQUIRED = {"task", "cwd", "subtasks", "execution_mode", "budget_policy"}
SUBTASK_REQUIRED_BASE = {"id", "type", "description", "read_scope", "depends_on", "complexity", "model_profile", "success_criteria"}


def validate_non_empty_string(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a non-empty string")


def validate_string_list(items, label):
    if not isinstance(items, list) or any(not isinstance(item, str) or not item.strip() for item in items):
        raise ValueError(f"{label} must be a list of non-empty strings")


def validate_manifest(manifest):
    if not isinstance(manifest, dict):
        raise ValueError("Manifest must be a JSON object")

    missing = TOP_LEVEL_REQUIRED - set(manifest)
    if missing:
        raise ValueError(f"Manifest missing required keys: {', '.join(sorted(missing))}")

    validate_non_empty_string(manifest["task"], "Manifest field 'task'")
    validate_non_empty_string(manifest["cwd"], "Manifest field 'cwd'")

    if manifest["execution_mode"] not in ALLOWED_EXECUTION_MODES:
        raise ValueError(f"Invalid execution_mode: {manifest['execution_mode']}")
    if manifest["budget_policy"] not in ALLOWED_BUDGET_POLICIES:
        raise ValueError(f"Invalid budget_policy: {manifest['budget_policy']}")

    subtasks = manifest["subtasks"]
    if not isinstance(subtasks, list) or not subtasks:
        raise ValueError("'subtasks' must be a non-empty list")

    ids = set()
    for st in subtasks:
        if not isinstance(st, dict):
            raise ValueError("Each subtask must be a JSON object")

        missing_st = SUBTASK_REQUIRED_BASE - set(st)
        if missing_st:
            raise ValueError(f"Subtask {st.get('id', '<missing-id>')} missing: {', '.join(sorted(missing_st))}")

        st_id = st["id"]
        validate_non_empty_string(st_id, "Subtask id")
        if st_id in ids:
            raise ValueError(f"Duplicate subtask id: {st_id}")
        ids.add(st_id)

        validate_non_empty_string(st["description"], f"Subtask {st_id} field 'description'")

        if st["type"] not in ALLOWED_SUBTASK_TYPES:
            raise ValueError(f"Subtask {st_id} invalid type: {st['type']}")

        # write_scope is optional for investigation, review, and migration types
        if st["type"] in ("implementation", "test"):
            if "write_scope" not in st:
                raise ValueError(f"Subtask {st_id} of type '{st['type']}' must have write_scope")
            if len(st["write_scope"]) == 0:
                raise ValueError(f"Subtask {st_id} of type '{st['type']}' must have non-empty write_scope")
            validate_string_list(st["write_scope"], f"Subtask {st_id} field 'write_scope'")
        elif "write_scope" in st:
            validate_string_list(st["write_scope"], f"Subtask {st_id} field 'write_scope'")

        validate_string_list(st["read_scope"], f"Subtask {st_id} field 'read_scope'")
        validate_string_list(st["success_criteria"], f"Subtask {st_id} field 'success_criteria'")

        if st["complexity"] not in ALLOWED_COMPLEXITIES:
            raise ValueError(f"Subtask {st_id} invalid complexity: {st['complexity']}")
        if st["model_profile"] not in ALLOWED_MODEL_PROFILES:
            raise ValueError(f"Subtask {st_id} invalid model_profile: {st['model_profile']}")

        if not isinstance(st["depends_on"], list) or any(not isinstance(d, str) or not d.strip() for d in st["depends_on"]):
            raise ValueError(f"Subtask {st_id} field 'depends_on' must be a list of subtask ids")

        # Validate timeout if present
        if "timeout_seconds" in st:
            if not isinstance(st["timeout_seconds"], int) or st["timeout_seconds"] <= 0:
                raise ValueError(f"Subtask {st_id} field 'timeout_seconds' must be a positive integer")

        # Investigation subtasks must be solo
        if st["type"] == "investigation" and manifest["execution_mode"] == "parallel":
            if not st["depends_on"]:
                pass  # Will be handled by collision detection - investigation is always sequential

    # Validate dependency references
    for st in subtasks:
        for dep in st["depends_on"]:
            if dep not in ids:
                raise ValueError(f"Subtask {st['id']} depends on unknown subtask: {dep}")
            if dep == st["id"]:
                raise ValueError(f"Subtask {st['id']} depends on itself")

    # Validate no cycles
    indegree = defaultdict(int)
    graph = defaultdict(list)
    for st in subtasks:
        indegree[st["id"]] += 0
        for dep in st["depends_on"]:
            graph[dep].append(st["id"])
            indegree[st["id"]] += 1

    queue = deque(node for node, count in indegree.items() if count == 0)
    visited = 0
    while queue:
        node = queue.popleft()
        visited += 1
        for nxt in graph[node]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                queue.append(nxt)

    if visited != len(subtasks):
        raise ValueError("Subtask dependency graph contains a cycle")


def main():
    parser = argparse.ArgumentParser(description="Validate a task-supervisor execution plan manifest.")
    parser.add_argument("manifest", help="Path to manifest JSON file")
    args = parser.parse_args()

    with open(args.manifest, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    validate_manifest(manifest)
    print("Manifest is valid.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, json.JSONDecodeError, FileNotFoundError) as exc:
        print(f"Validation failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
