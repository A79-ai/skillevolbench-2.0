#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
PYTHON_BIN="${PYTHON_BIN:-python3}"
"$PYTHON_BIN" - <<'__SKILL_EVOL_SOLVE_PY_0__'
from __future__ import annotations

import os
from pathlib import Path
from textwrap import dedent

PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", "/root/task")).resolve()

FILES = {
    "join_selector.py": dedent(
        """
        from __future__ import annotations


        def choose_join_columns(user_columns: list[str], transaction_columns: list[str]) -> tuple[str, str]:
            if "id" in user_columns and "user_id" in transaction_columns:
                return "id", "user_id"
            raise KeyError("Expected users.id and transactions.user_id")
        """
    ),
    # The users export repeats ids ('_OLD'/'_TEMP' rows, blank or 'NA' names).
    # Cleaning keeps one valid row per user (the last, as generate_data.py says),
    # so each transaction joins once and coverage is preserved.
    "schema_cleaner.py": None,
}

cleaner_path = PROJECT_ROOT / "schema_cleaner.py"
cleaner = cleaner_path.read_text(encoding="utf-8")
old_users = """    cleaned = cleaned.dropna(subset=["id", "name"])
    cleaned["id"] = cleaned["id"].astype(int)
    cleaned["email"]"""
new_users = """    cleaned = cleaned[~cleaned["name"].str.lower().isin({"", "na", "nan", "null", "none", "n/a"})]
    cleaned = cleaned[cleaned["id"].notna() & (cleaned["id"] % 1 == 0)]
    cleaned = cleaned.dropna(subset=["id", "name"])
    cleaned["id"] = cleaned["id"].astype(int)
    cleaned = cleaned.drop_duplicates(subset=["id"], keep="last")
    cleaned["email"]"""
assert old_users in cleaner
FILES["schema_cleaner.py"] = cleaner.replace(old_users, new_users)

for relative_path, content in FILES.items():
    target = PROJECT_ROOT / relative_path
    target.write_text(content, encoding="utf-8")
    print(f"wrote {target}")
__SKILL_EVOL_SOLVE_PY_0__
