"""Zero-dependency YAML 1.2 subset loader tailored for EyeEh-deep catalog files.

Supports block mappings, block sequences, flow mappings/sequences, single- and
double-quoted scalars (including escapes), indented multiline plain/quoted
scalars (folded with spaces, matching PyYAML safe_dump), literal (|) and
folded (>) block scalars, comments, booleans, ints, floats, and nulls.
"""

from __future__ import annotations

from pathlib import Path
import re
from typing import Any


class YamlError(ValueError):
    """Raised when YAML input cannot be parsed cleanly."""


_INT_RE = re.compile(r"^[+-]?[0-9]+$")
_FLOAT_RE = re.compile(r"^[+-]?(?:[0-9]+\.[0-9]*|\.[0-9]+|[0-9]+[eE][+-]?[0-9]+|[0-9]+\.[0-9]*[eE][+-]?[0-9]+)$")


def _strip_comment(line: str) -> str:
    """Strip an unquoted trailing # comment (requires leading whitespace or start of line)."""
    in_single = False
    in_double = False
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if ch == "'" and not in_double:
            if in_single and i + 1 < n and line[i + 1] == "'":
                i += 2
                continue
            in_single = not in_single
        elif ch == '"' and not in_single:
            if ch == '"' and i > 0 and line[i - 1] == "\\":
                # Count consecutive backslashes before quote
                bs = 0
                j = i - 1
                while j >= 0 and line[j] == "\\":
                    bs += 1
                    j -= 1
                if bs % 2 == 1:
                    i += 1
                    continue
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if i == 0 or line[i - 1] in (" ", "\t"):
                return line[:i].rstrip()
        i += 1
    return line.rstrip()


def _split_mapping_kv(text: str) -> tuple[str, str] | None:
    """Split 'key: value' respecting quotes and flow brackets. Returns None if not a mapping entry."""
    in_single = False
    in_double = False
    depth = 0
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == "'" and not in_double:
            if in_single and i + 1 < n and text[i + 1] == "'":
                i += 2
                continue
            in_single = not in_single
        elif ch == '"' and not in_single:
            if i > 0 and text[i - 1] == "\\":
                bs = 0
                j = i - 1
                while j >= 0 and text[j] == "\\":
                    bs += 1
                    j -= 1
                if bs % 2 == 1:
                    i += 1
                    continue
            in_double = not in_double
        elif not in_single and not in_double:
            if ch in ("[", "{"):
                depth += 1
            elif ch in ("]", "}"):
                depth = max(0, depth - 1)
            elif ch == ":" and depth == 0:
                if i + 1 == n or text[i + 1] in (" ", "\t"):
                    key = text[:i].strip()
                    val = text[i + 1 :].strip()
                    return key, val
        i += 1
    return None


def _parse_double_quoted(raw: str) -> str:
    if len(raw) < 2 or raw[0] != '"' or raw[-1] != '"':
        raise YamlError(f"Unterminated double-quoted string: {raw!r}")
    inner = raw[1:-1]
    out: list[str] = []
    i = 0
    n = len(inner)
    esc_map = {
        '"': '"',
        "\\": "\\",
        "/": "/",
        "n": "\n",
        "r": "\r",
        "t": "\t",
        "b": "\b",
        "f": "\f",
        "0": "\0",
        " ": " ",
    }
    while i < n:
        ch = inner[i]
        if ch == "\\" and i + 1 < n:
            nxt = inner[i + 1]
            if nxt in esc_map:
                out.append(esc_map[nxt])
                i += 2
                continue
            if nxt == "x" and i + 3 < n:
                out.append(chr(int(inner[i + 2 : i + 4], 16)))
                i += 4
                continue
            if nxt == "u" and i + 5 < n:
                out.append(chr(int(inner[i + 2 : i + 6], 16)))
                i += 6
                continue
            if nxt == "U" and i + 9 < n:
                out.append(chr(int(inner[i + 2 : i + 10], 16)))
                i += 10
                continue
            raise YamlError(f"Unsupported escape sequence \\{nxt} in double-quoted string")
        out.append(ch)
        i += 1
    return "".join(out)


def _parse_single_quoted(raw: str) -> str:
    if len(raw) < 2 or raw[0] != "'" or raw[-1] != "'":
        raise YamlError(f"Unterminated single-quoted string: {raw!r}")
    return raw[1:-1].replace("''", "'")


def _split_flow_items(inner: str) -> list[str]:
    items: list[str] = []
    buf: list[str] = []
    in_single = False
    in_double = False
    depth = 0
    i = 0
    n = len(inner)
    while i < n:
        ch = inner[i]
        if ch == "'" and not in_double:
            buf.append(ch)
            if in_single and i + 1 < n and inner[i + 1] == "'":
                buf.append("'")
                i += 2
                continue
            in_single = not in_single
        elif ch == '"' and not in_single:
            buf.append(ch)
            if i > 0 and inner[i - 1] == "\\":
                bs = 0
                j = i - 1
                while j >= 0 and inner[j] == "\\":
                    bs += 1
                    j -= 1
                if bs % 2 == 1:
                    i += 1
                    continue
            in_double = not in_double
        elif not in_single and not in_double:
            if ch in ("[", "{"):
                depth += 1
                buf.append(ch)
            elif ch in ("]", "}"):
                depth = max(0, depth - 1)
                buf.append(ch)
            elif ch == "," and depth == 0:
                piece = "".join(buf).strip()
                if piece:
                    items.append(piece)
                buf = []
            else:
                buf.append(ch)
        else:
            buf.append(ch)
        i += 1
    tail = "".join(buf).strip()
    if tail:
        items.append(tail)
    return items


def _parse_scalar(raw: str) -> Any:
    s = raw.strip()
    if s == "" or s in ("null", "Null", "NULL", "~"):
        return None
    if s in ("true", "True", "TRUE"):
        return True
    if s in ("false", "False", "FALSE"):
        return False
    if s.startswith('"') and s.endswith('"') and len(s) >= 2:
        return _parse_double_quoted(s)
    if s.startswith("'") and s.endswith("'") and len(s) >= 2:
        return _parse_single_quoted(s)
    if s.startswith("[") and s.endswith("]"):
        inner = s[1:-1].strip()
        if not inner:
            return []
        return [_parse_scalar(item) for item in _split_flow_items(inner)]
    if s.startswith("{") and s.endswith("}"):
        inner = s[1:-1].strip()
        if not inner:
            return {}
        obj: dict[str, Any] = {}
        for item in _split_flow_items(inner):
            kv = _split_mapping_kv(item)
            if kv is None:
                raise YamlError(f"Invalid flow mapping entry: {item!r}")
            k_raw, v_raw = kv
            key = str(_parse_key(k_raw))
            obj[key] = _parse_scalar(v_raw)
        return obj
    if _INT_RE.fullmatch(s):
        return int(s)
    if _FLOAT_RE.fullmatch(s):
        return float(s)
    return s


def _parse_key(raw: str) -> Any:
    s = raw.strip()
    if s.startswith('"') and s.endswith('"'):
        return _parse_double_quoted(s)
    if s.startswith("'") and s.endswith("'"):
        return _parse_single_quoted(s)
    return s


def _is_balanced_quoted(text: str) -> bool:
    s = text.strip()
    if not s:
        return True
    if s[0] == "'":
        i = 1
        while i < len(s):
            if s[i] == "'":
                if i + 1 < len(s) and s[i + 1] == "'":
                    i += 2
                    continue
                return i == len(s) - 1
            i += 1
        return False
    if s[0] == '"':
        i = 1
        while i < len(s):
            if s[i] == "\\" and i + 1 < len(s):
                i += 2
                continue
            if s[i] == '"':
                return i == len(s) - 1
            i += 1
        return False
    return True


def _is_balanced_flow(text: str) -> bool:
    in_single = False
    in_double = False
    depth = 0
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == "'" and not in_double:
            if in_single and i + 1 < n and text[i + 1] == "'":
                i += 2
                continue
            in_single = not in_single
        elif ch == '"' and not in_single:
            if i > 0 and text[i - 1] == "\\":
                bs = 0
                j = i - 1
                while j >= 0 and text[j] == "\\":
                    bs += 1
                    j -= 1
                if bs % 2 == 1:
                    i += 1
                    continue
            in_double = not in_double
        elif not in_single and not in_double:
            if ch in ("[", "{"):
                depth += 1
            elif ch in ("]", "}"):
                depth -= 1
        i += 1
    return depth == 0 and not in_single and not in_double


def _fold_lines(parts: list[str]) -> str:
    """Fold YAML plain/quoted multiline lines: single break -> space, blank lines -> newline."""
    out: list[str] = []
    blank_count = 0
    for part in parts:
        stripped = part.strip()
        if not stripped:
            blank_count += 1
            continue
        if not out:
            out.append(stripped)
        elif blank_count > 0:
            out.append("\n" * blank_count + stripped)
        else:
            out.append(" " + stripped)
        blank_count = 0
    return "".join(out)


class _Parser:
    def __init__(self, lines: list[str]) -> None:
        self.lines = lines
        self.pos = 0
        self.n = len(lines)

    def _skip_empty_and_comments(self) -> None:
        while self.pos < self.n:
            stripped = _strip_comment(self.lines[self.pos]).strip()
            if stripped == "" or stripped in ("---", "..."):
                self.pos += 1
                continue
            break

    def _peek_indent(self) -> int | None:
        self._skip_empty_and_comments()
        if self.pos >= self.n:
            return None
        line = self.lines[self.pos]
        return len(line) - len(line.lstrip(" "))

    def _parse_block_scalar(self, indicator: str, parent_indent: int) -> str:
        style = indicator[0]  # '|' or '>'
        chomp = "clip"
        if indicator.endswith("-"):
            chomp = "strip"
        elif indicator.endswith("+"):
            chomp = "keep"
        raw_lines: list[str] = []
        block_indent: int | None = None
        while self.pos < self.n:
            line = self.lines[self.pos]
            if line.strip() == "":
                raw_lines.append("")
                self.pos += 1
                continue
            ind = len(line) - len(line.lstrip(" "))
            if ind <= parent_indent:
                break
            if block_indent is None:
                block_indent = ind
            elif ind < block_indent:
                break
            raw_lines.append(line[block_indent:])
            self.pos += 1

        if style == "|":
            text = "\n".join(raw_lines)
        else:
            text = _fold_lines(raw_lines)

        text = text.rstrip("\n")
        if chomp == "clip":
            return text + "\n" if text or raw_lines else ""
        if chomp == "strip":
            return text
        trailing = 0
        for r in reversed(raw_lines):
            if r == "":
                trailing += 1
            else:
                break
        return text + ("\n" * (trailing + 1 if text else trailing))

    def _consume_multiline_scalar(self, initial: str, min_indent: int) -> Any:
        # Handle flow collections spanning multiple lines
        if initial.startswith(("[", "{")) and not _is_balanced_flow(initial):
            chunks = [initial]
            while self.pos < self.n and not _is_balanced_flow(" ".join(chunks)):
                nxt = _strip_comment(self.lines[self.pos]).strip()
                self.pos += 1
                if nxt:
                    chunks.append(nxt)
            return _parse_scalar(" ".join(chunks))

        # Handle quoted scalar spanning multiple lines
        if initial.startswith(("'", '"')) and not _is_balanced_quoted(initial):
            chunks = [initial]
            while self.pos < self.n:
                nxt = self.lines[self.pos]
                ind = len(nxt) - len(nxt.lstrip(" "))
                if nxt.strip() != "" and ind < min_indent:
                    break
                chunks.append(nxt.strip())
                self.pos += 1
                if _is_balanced_quoted(" ".join(chunks)):
                    break
            folded = _fold_lines(chunks)
            return _parse_scalar(folded)

        # Already quoted/flow/special single-line value
        if initial.startswith(("'", '"', "[", "{")):
            return _parse_scalar(initial)

        # Plain scalar that may continue onto more indented lines
        parts = [initial]
        while self.pos < self.n:
            raw = self.lines[self.pos]
            cleaned = _strip_comment(raw)
            if cleaned.strip() == "":
                # Peek ahead to see if continuation exists
                look = self.pos + 1
                while look < self.n and _strip_comment(self.lines[look]).strip() == "":
                    look += 1
                if look < self.n:
                    look_ind = len(self.lines[look]) - len(self.lines[look].lstrip(" "))
                    look_txt = _strip_comment(self.lines[look]).strip()
                    if look_ind >= min_indent and not look_txt.startswith("- "):
                        parts.append("")
                        self.pos += 1
                        continue
                break
            ind = len(cleaned) - len(cleaned.lstrip(" "))
            if ind < min_indent:
                break
            stripped = cleaned.strip()
            parts.append(stripped)
            self.pos += 1
        return _parse_scalar(_fold_lines(parts))

    def parse_node(self, min_indent: int = 0) -> Any:
        ind = self._peek_indent()
        if ind is None or ind < min_indent:
            return None
        line = _strip_comment(self.lines[self.pos]).lstrip(" ")
        if line == "-" or line.startswith("- "):
            return self.parse_seq(ind)
        if _split_mapping_kv(line) is not None:
            return self.parse_map(ind)
        self.pos += 1
        return self._consume_multiline_scalar(line, ind + 1)

    def parse_seq(self, indent: int) -> list[Any]:
        items: list[Any] = []
        while True:
            ind = self._peek_indent()
            if ind is None or ind < indent:
                break
            if ind > indent:
                raise YamlError(f"Unexpected indentation at line {self.pos + 1}: {self.lines[self.pos]!r}")
            raw_line = self.lines[self.pos]
            line = _strip_comment(raw_line).lstrip(" ")
            if not (line == "-" or line.startswith("- ")):
                break
            self.pos += 1
            after = line[1:].strip() if len(line) > 1 else ""
            if after == "":
                nxt_ind = self._peek_indent()
                if nxt_ind is None or nxt_ind <= indent:
                    items.append(None)
                else:
                    items.append(self.parse_node(indent + 1))
                continue
            if after in ("|", "|-", "|+", ">", ">-", ">+"):
                items.append(self._parse_block_scalar(after, indent))
                continue
            if after.startswith("- "):
                # Inline nested sequence
                sub_indent = indent + 2
                self.pos -= 1
                self.lines[self.pos] = (" " * sub_indent) + after
                items.append(self.parse_seq(sub_indent))
                continue
            kv = _split_mapping_kv(after)
            if kv is not None:
                # Mapping starting on same line as '-'
                sub_indent = indent + (len(line) - len(line.lstrip())) + 2
                items.append(self._parse_inline_map_item(kv, indent, sub_indent))
                continue
            items.append(self._consume_multiline_scalar(after, indent + 1))
        return items

    def _parse_inline_map_item(self, first_kv: tuple[str, str], seq_indent: int, map_indent: int) -> dict[str, Any]:
        obj: dict[str, Any] = {}
        k_raw, v_raw = first_kv
        key = str(_parse_key(k_raw))
        obj[key] = self._parse_map_value(v_raw, map_indent, seq_indent)
        while True:
            ind = self._peek_indent()
            if ind is None or ind <= seq_indent:
                break
            if ind != map_indent:
                if ind > map_indent:
                    raise YamlError(f"Unexpected indentation at line {self.pos + 1}: {self.lines[self.pos]!r}")
                break
            line = _strip_comment(self.lines[self.pos]).lstrip(" ")
            if line == "-" or line.startswith("- "):
                break
            kv = _split_mapping_kv(line)
            if kv is None:
                raise YamlError(f"Expected mapping key/value at line {self.pos + 1}: {self.lines[self.pos]!r}")
            self.pos += 1
            obj[str(_parse_key(kv[0]))] = self._parse_map_value(kv[1], map_indent, seq_indent)
        return obj

    def _parse_map_value(self, v_raw: str, key_indent: int, parent_indent: int) -> Any:
        if v_raw == "":
            nxt_ind = self._peek_indent()
            if nxt_ind is None:
                return None
            nxt_line = _strip_comment(self.lines[self.pos]).lstrip(" ")
            if nxt_ind == key_indent and (nxt_line == "-" or nxt_line.startswith("- ")):
                return self.parse_seq(nxt_ind)
            if nxt_ind <= key_indent:
                return None
            return self.parse_node(key_indent + 1)
        if v_raw in ("|", "|-", "|+", ">", ">-", ">+"):
            return self._parse_block_scalar(v_raw, key_indent)
        return self._consume_multiline_scalar(v_raw, key_indent + 1)

    def parse_map(self, indent: int) -> dict[str, Any]:
        obj: dict[str, Any] = {}
        while True:
            ind = self._peek_indent()
            if ind is None or ind < indent:
                break
            if ind > indent:
                raise YamlError(f"Unexpected indentation at line {self.pos + 1}: {self.lines[self.pos]!r}")
            line = _strip_comment(self.lines[self.pos]).lstrip(" ")
            if line == "-" or line.startswith("- "):
                break
            kv = _split_mapping_kv(line)
            if kv is None:
                raise YamlError(f"Expected mapping key/value at line {self.pos + 1}: {self.lines[self.pos]!r}")
            self.pos += 1
            key = str(_parse_key(kv[0]))
            obj[key] = self._parse_map_value(kv[1], indent, indent - 1)
        return obj


def loads(text: str) -> Any:
    """Parse a YAML string into Python primitives, lists, and dicts."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = normalized.split("\n")
    parser = _Parser(lines)
    return parser.parse_node(0)


def load_yaml(path: Path) -> Any:
    """Load and parse a UTF-8 YAML file from disk."""
    return loads(path.read_text(encoding="utf-8"))
