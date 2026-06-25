#!/usr/bin/env python3
import argparse
import json
import sys


def check_update(address, before, after):
    before = before or {}
    after = after or {}

    all_keys = set(list(before.keys()) + list(after.keys()))
    changed = [k for k in all_keys if before.get(k) != after.get(k)]

    non_tags_changed = [k for k in changed if k != "tags"]
    if non_tags_changed:
        return False, f"non-tags attributes modified: {non_tags_changed}"

    if "tags" not in changed:
        return True, None

    bt = before.get("tags") or {}
    at = after.get("tags") or {}
    all_tag_keys = set(list(bt.keys()) + list(at.keys()))
    changed_tags = [k for k in all_tag_keys if bt.get(k) != at.get(k)]

    non_commit_tags = [k for k in changed_tags if k != "GitCommitHash"]
    if non_commit_tags:
        return False, f"non-GitCommitHash tags modified: {non_commit_tags}"

    return True, None


def main():
    parser = argparse.ArgumentParser(
        description="Validate a terraform plan JSON before applying."
    )
    parser.add_argument("plan_file", help="Path to tfplan.json")
    args = parser.parse_args()

    try:
        with open(args.plan_file) as f:
            plan = json.load(f)
    except FileNotFoundError:
        print(f"Error: file not found: {args.plan_file}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error: failed to parse JSON: {e}")
        sys.exit(1)

    changes = plan.get("resource_changes", [])
    if not changes:
        print("No resource changes. Safe to apply.")
        sys.exit(0)

    violations = []

    for change in changes:
        address = change.get("address", "<unknown>")
        actions = change.get("change", {}).get("actions", [])

        # no-op and read are always fine
        if set(actions) <= {"no-op", "read"}:
            continue

        if actions == ["create"]:
            continue

        if actions == ["update"]:
            before = change["change"].get("before")
            after = change["change"].get("after")
            ok, reason = check_update(address, before, after)
            if not ok:
                violations.append(f"  {address}: {reason}")
            continue

        # delete, replace, or anything unexpected
        violations.append(f"  {address}: action {actions} is not permitted")

    if violations:
        print("Plan validation FAILED — the following changes are not allowed:\n")
        for v in violations:
            print(v)
        sys.exit(1)

    print("Plan validation PASSED. Safe to apply.")


if __name__ == "__main__":
    main()
