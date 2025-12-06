from __future__ import annotations

import ast
import json
from pathlib import Path
from typing import Iterable, List


def extract_python_metadata(code: str) -> dict:
    meta = {"arg_names": [], "has_loop": False}
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return meta
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            meta["arg_names"].extend(arg.arg for arg in node.args.args)
        if isinstance(node, (ast.For, ast.While)):
            meta["has_loop"] = True
    meta["arg_names"] = list(sorted(set(meta["arg_names"])))
    return meta


def load_tasks(tasks_path: Path) -> List[dict]:
    if not tasks_path.exists():
        return []
    data = json.loads(tasks_path.read_text())
    documents: List[dict] = []
    for idx, task in enumerate(data):
        documents.append(
            {
                "type": "task",
                "title": task.get("title"),
                "description": task.get("description"),
                "language": task.get("language"),
                "file_path": f"task:{idx}",
                "start_line": None,
                "end_line": None,
                "content": task.get("solution", "") + "\n" + task.get("description", ""),
                "tags": ",".join(task.get("tags", [])) if task.get("tags") else None,
                "extra_metadata": None,
            }
        )
    return documents


def split_code(code: str, chunk_size: int = 40) -> Iterable[tuple[int, str]]:
    lines = code.splitlines()
    for i in range(0, len(lines), chunk_size):
        chunk = "\n".join(lines[i : i + chunk_size])
        yield i + 1, chunk


def load_code_snippets(code_dir: Path) -> List[dict]:
    documents: List[dict] = []
    language_map = {
        ".py": "python",
        ".js": "javascript",
        ".ts": "typescript",
        ".java": "java",
        ".cpp": "cpp",
    }
    for path in code_dir.rglob("*"):
        if not path.is_file() or path.suffix not in language_map:
            continue
        language = language_map[path.suffix]
        content = path.read_text(encoding="utf-8")
        for start_line, snippet in split_code(content):
            extra = extract_python_metadata(snippet) if language == "python" else None
            documents.append(
                {
                    "type": "code",
                    "title": path.name,
                    "description": None,
                    "language": language,
                    "file_path": str(path),
                    "start_line": start_line,
                    "end_line": start_line + len(snippet.splitlines()),
                    "content": snippet,
                    "tags": None,
                    "extra_metadata": extra,
                }
            )
    return documents
