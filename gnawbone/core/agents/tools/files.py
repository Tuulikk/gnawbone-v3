from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any

from gnawbone.core.agents.tools import Tool, ToolParameter, ToolParameterType, ToolResult, ToolRegistry


class FileTools:
    def __init__(self, workspace: str | None = None):
        self.workspace = Path(workspace).resolve() if workspace else Path.cwd().resolve()
        self.max_file_size = 1024 * 1024  # 1MB

    def _resolve_path(self, path: str) -> Path:
        p = Path(path)
        if not p.is_absolute():
            p = self.workspace / p
        p = p.resolve()
        if not str(p).startswith(str(self.workspace)):
            raise PermissionError(f"Path outside workspace: {path}")
        return p

    def tool_read(self, path: str, start_line: int | None = None, end_line: int | None = None) -> ToolResult:
        try:
            full = self._resolve_path(path)
            if not full.exists():
                return ToolResult.fail(f"File not found: {path}")
            if full.stat().st_size > self.max_file_size:
                return ToolResult.fail(f"File too large (>1MB): {path}")

            content = full.read_text(encoding="utf-8", errors="replace")
            if start_line is not None:
                lines = content.split("\n")
                content = "\n".join(lines[start_line - 1 : end_line])
            return ToolResult.ok(content, {"path": str(full), "size": len(content), "line_count": content.count("\n") + 1})
        except Exception as e:
            return ToolResult.fail(f"Read error: {e}")

    def tool_write(self, path: str, content: str) -> ToolResult:
        try:
            full = self._resolve_path(path)
            full.parent.mkdir(parents=True, exist_ok=True)
            full.write_text(content, encoding="utf-8")
            return ToolResult.ok(f"Written {len(content)} bytes to {path}", {"path": str(full)})
        except Exception as e:
            return ToolResult.fail(f"Write error: {e}")

    def tool_edit(self, path: str, old_text: str, new_text: str) -> ToolResult:
        try:
            full = self._resolve_path(path)
            if not full.exists():
                return ToolResult.fail(f"File not found: {path}")
            content = full.read_text(encoding="utf-8")
            if old_text not in content:
                return ToolResult.fail(f"old_text not found in {path}")
            new_content = content.replace(old_text, new_text, 1)
            full.write_text(new_content, encoding="utf-8")
            return ToolResult.ok(f"Replaced in {path}", {"path": str(full)})
        except Exception as e:
            return ToolResult.fail(f"Edit error: {e}")

    def tool_list(self, directory: str = ".", pattern: str | None = None) -> ToolResult:
        try:
            full = self._resolve_path(directory)
            if not full.is_dir():
                return ToolResult.fail(f"Not a directory: {directory}")
            items = []
            for f in full.iterdir():
                name = f.name
                if pattern and not re.search(pattern, name):
                    continue
                items.append({
                    "name": name,
                    "type": "dir" if f.is_dir() else "file",
                    "size": f.stat().st_size if f.is_file() else 0,
                })
            return ToolResult.ok(
                f"Found {len(items)} items in {directory}",
                {"items": items, "count": len(items)},
            )
        except Exception as e:
            return ToolResult.fail(f"List error: {e}")

    def tool_search(self, pattern: str, directory: str = ".", file_pattern: str | None = None) -> ToolResult:
        try:
            full = self._resolve_path(directory)
            matches = []
            for f in full.rglob("*"):
                if not f.is_file():
                    continue
                if file_pattern and not re.search(file_pattern, f.name):
                    continue
                try:
                    content = f.read_text(encoding="utf-8", errors="replace")
                    if re.search(pattern, content, re.MULTILINE):
                        matches.append(str(f.relative_to(self.workspace)))
                except Exception:
                    continue
            return ToolResult.ok(
                f"Found {len(matches)} files matching '{pattern}'",
                {"files": matches, "count": len(matches)},
            )
        except Exception as e:
            return ToolResult.fail(f"Search error: {e}")


def register_file_tools(registry: ToolRegistry, workspace: str | None = None) -> FileTools:
    ft = FileTools(workspace)
    registry.register_multiple([
        Tool(
            name="file_read",
            description=f"Read a file (workspace: {ft.workspace})",
            function=ft.tool_read,
            parameters=[
                ToolParameter(name="path", type=ToolParameterType.STRING, description="File path (absolute or relative to workspace)"),
                ToolParameter(name="start_line", type=ToolParameterType.INTEGER, description="Optional start line (1-indexed)", required=False),
                ToolParameter(name="end_line", type=ToolParameterType.INTEGER, description="Optional end line", required=False),
            ],
        ),
        Tool(
            name="file_write",
            description=f"Write/create a file (workspace: {ft.workspace})",
            function=ft.tool_write,
            parameters=[
                ToolParameter(name="path", type=ToolParameterType.STRING, description="File path"),
                ToolParameter(name="content", type=ToolParameterType.STRING, description="File content"),
            ],
        ),
        Tool(
            name="file_edit",
            description=f"Find and replace in a file (workspace: {ft.workspace})",
            function=ft.tool_edit,
            parameters=[
                ToolParameter(name="path", type=ToolParameterType.STRING, description="File path"),
                ToolParameter(name="old_text", type=ToolParameterType.STRING, description="Text to replace"),
                ToolParameter(name="new_text", type=ToolParameterType.STRING, description="Replacement text"),
            ],
        ),
        Tool(
            name="file_list",
            description=f"List directory contents (workspace: {ft.workspace})",
            function=ft.tool_list,
            parameters=[
                ToolParameter(name="directory", type=ToolParameterType.STRING, description="Directory path", required=False),
                ToolParameter(name="pattern", type=ToolParameterType.STRING, description="Optional regex pattern to filter names", required=False),
            ],
        ),
        Tool(
            name="file_search",
            description=f"Search for text in files (workspace: {ft.workspace})",
            function=ft.tool_search,
            parameters=[
                ToolParameter(name="pattern", type=ToolParameterType.STRING, description="Regex pattern to search for"),
                ToolParameter(name="directory", type=ToolParameterType.STRING, description="Directory to search in", required=False),
                ToolParameter(name="file_pattern", type=ToolParameterType.STRING, description="Optional regex pattern to filter filenames", required=False),
            ],
        ),
    ])
    return ft
