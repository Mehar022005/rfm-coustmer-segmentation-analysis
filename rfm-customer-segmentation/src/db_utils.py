"""Small helpers for running .sql files against MySQL."""
import re
from pathlib import Path

import pandas as pd
from sqlalchemy import text


def _strip_comments(sql: str) -> str:
    return "\n".join(l for l in sql.splitlines() if not l.strip().startswith("--"))


def run_sql_file(engine, path: Path) -> None:
    """Execute every ';'-separated statement in a .sql file."""
    statements = [s.strip() for s in _strip_comments(Path(path).read_text()).split(";") if s.strip()]
    with engine.begin() as conn:
        for stmt in statements:
            conn.execute(text(stmt))
    print(f"Executed {len(statements)} statements from {Path(path).name}")


def read_named_queries(path: Path) -> dict:
    """Parse a .sql file where each query is preceded by '-- name: <query_name>'."""
    content = Path(path).read_text()
    parts = re.split(r"^-- name:\s*(\w+)\s*$", content, flags=re.MULTILINE)
    return {parts[i]: _strip_comments(parts[i + 1]).strip().rstrip(";")
            for i in range(1, len(parts), 2)}


def run_named_queries(engine, path: Path) -> dict:
    """Run every named query and return {name: DataFrame}."""
    return {name: pd.read_sql(text(q), engine)
            for name, q in read_named_queries(path).items()}
