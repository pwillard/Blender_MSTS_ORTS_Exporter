"""FFEDIT-compatible grammar engine for Simis/Kuju binary and text files.

This mirrors the behaviour recovered from FFEDITC_UNICODE.EXE:

* BNF files use ``Name ==> body .`` for token blocks and ``name = body .`` for
  inline constructs; ``[ ]`` is optional, ``{ }`` is one-or-more, ``|`` picks
  the first alternative that matches (PEG semantics, no count fields used).
* Binary blocks are ``u32 token-id, u32 size, u8 label-chars, UTF-16 label,
  content``.  Token ids carry the SIDN range in the high word (core = 0,
  TRAIN application tokens = 4).
* Text output follows FFEDIT's writer layout (tabs, 1024-column wrapping,
  closing parenthesis placement, quoting and long-string continuation).

The module is used for world (.w) and terrain (.t) files; shape files keep
ORZIP's original engine, which is tolerant of non-conforming third-party
shapes.  FFEDIT has no terrain grammar; the terrain BNF comes from James Ross's
msts-tools (BSD licence, see THIRD_PARTY_NOTICES.md) and its ``:buffer`` type
is written as hex lines, an ORZIP extension.
"""
from __future__ import annotations

import re
import struct
from dataclasses import dataclass, field

CR = chr(13)
LF = chr(10)
CRLF = CR + LF
TAB = chr(9)
BACKSLASH = chr(92)
QUOTE = '"'

PRIMITIVES = ("string", "sint", "uint", "dword", "byte", "float", "token", "buffer")
SIDN_TRAIN = 4
WRAP_COLUMN = 0x400
# ``:buffer`` (terrain.bnf) is an opaque byte run that fills the rest of its
# block.  ORZIP writes it as lowercase hex, this many digits per text line.
BUFFER_HEX_LINE = 64
_HEX_RE = re.compile(r"(?:[0-9A-Fa-f]{2})+")


class GrammarError(Exception):
    pass


@dataclass
class Scalar:
    type: str
    value: object


@dataclass
class Node:
    name: str
    label: str | None
    items: list = field(default_factory=list)
    token_id: int = 0


@dataclass
class Rule:
    name: str
    lname: str
    kind: str  # "block", "construct" or "literal"
    expr: tuple
    token_id: int | None = None
    display_name: str | None = None


# ---------------------------------------------------------------------------
# Token tables
# ---------------------------------------------------------------------------

class TokenTable:
    def __init__(self, defs_module) -> None:
        self.by_id: dict[int, str] = {}
        self.by_name: dict[str, int] = {}
        for index, name in enumerate(defs_module.CORE_TOKEN_NAMES):
            self.by_id.setdefault(index, name)
            self.by_name.setdefault(name.lower(), index)
        for index, name in enumerate(defs_module.APP_TOKEN_SEQUENCE):
            token_id = (SIDN_TRAIN << 16) | (index + 1)
            self.by_id.setdefault(token_id, name)
            self.by_name.setdefault(name.lower(), token_id)

    def name(self, token_id: int) -> str | None:
        return self.by_id.get(token_id)

    def id(self, name: str) -> int | None:
        return self.by_name.get(name.lower())


# ---------------------------------------------------------------------------
# BNF parsing
# ---------------------------------------------------------------------------

_BNF_TOKEN_RE = re.compile(r'==>|"[^"]*"|[A-Za-z_][A-Za-z0-9_]*|[0-9]+|[:,\[\]{}|.=]')


def _bnf_tokens(source: str) -> list[str]:
    source = re.sub(r"/\*.*?\*/", " ", source, flags=re.S)
    return _BNF_TOKEN_RE.findall(source)


class Grammar:
    def __init__(self, source: str, tokens: TokenTable, file_type: str | None = None) -> None:
        self.tokens = tokens
        self.rules: dict[str, Rule] = {}
        self.file_type = file_type
        self.file_version: str | None = None
        self._parse(_bnf_tokens(source))
        self._resolve()

    # -- parsing ------------------------------------------------------------
    def _parse(self, toks: list[str]) -> None:
        i = 0
        n = len(toks)
        while i < n:
            name = toks[i]
            if i + 1 >= n or toks[i + 1] not in ("==>", "="):
                if name == "EOF":
                    i += 1
                    continue
                raise GrammarError(f"BNF: expected '==>' or '=' after {name!r}")
            op = toks[i + 1]
            j = i + 2
            depth = 0
            while j < n and not (toks[j] == "." and depth == 0):
                if toks[j] in "[{":
                    depth += 1
                elif toks[j] in "]}":
                    depth -= 1
                j += 1
            if j >= n:
                raise GrammarError(f"BNF: rule {name!r} is not terminated by '.'")
            body = toks[i + 2 : j]
            i = j + 1
            if body and body[0].startswith(QUOTE):
                literal = body[0].strip(QUOTE)
                if name.upper() == "FILE_TYPE":
                    self.file_type = literal
                elif name.upper() == "FILE_TYPE_VER":
                    self.file_version = literal
                self.rules[name.lower()] = Rule(name, name.lower(), "literal", ("lit", literal))
                continue
            expr, pos = self._parse_alt(body, 0, name)
            if pos != len(body):
                raise GrammarError(f"BNF: unexpected {body[pos]!r} in rule {name!r}")
            kind = "block" if op == "==>" else "construct"
            self.rules[name.lower()] = Rule(name, name.lower(), kind, expr)

    def _parse_alt(self, body: list[str], pos: int, rule: str) -> tuple[tuple, int]:
        alternatives = []
        seq, pos = self._parse_seq(body, pos, rule)
        alternatives.append(seq)
        while pos < len(body) and body[pos] == "|":
            seq, pos = self._parse_seq(body, pos + 1, rule)
            alternatives.append(seq)
        if len(alternatives) == 1:
            return alternatives[0], pos
        return ("alt", alternatives), pos

    def _parse_seq(self, body: list[str], pos: int, rule: str) -> tuple[tuple, int]:
        items = []
        while pos < len(body) and body[pos] not in ("|", "]", "}"):
            tok = body[pos]
            if tok == ":":
                if pos + 1 >= len(body):
                    raise GrammarError(f"BNF: dangling ':' in rule {rule!r}")
                ref = body[pos + 1]
                pos += 2
                if pos < len(body) and body[pos] == ",":
                    pos += 2  # field name, informational only
                items.append(("ref", ref.lower()))
            elif tok in ("[", "{"):
                close = "]" if tok == "[" else "}"
                inner, pos = self._parse_alt(body, pos + 1, rule)
                if pos >= len(body) or body[pos] != close:
                    raise GrammarError(f"BNF: missing {close!r} in rule {rule!r}")
                pos += 1
                items.append(("opt" if tok == "[" else "rep", inner))
            else:
                raise GrammarError(f"BNF: unexpected {tok!r} in rule {rule!r}")
        if len(items) == 1:
            return items[0], pos
        return ("seq", items), pos

    # -- resolution -----------------------------------------------------------
    def _resolve(self) -> None:
        for rule in self.rules.values():
            if rule.kind == "block":
                token_id = self.tokens.id(rule.name)
                if token_id is None:
                    raise GrammarError(f"BNF: no token id for block {rule.name!r}")
                rule.token_id = token_id
                rule.display_name = self.tokens.name(token_id) or rule.name
        for rule in self.rules.values():
            rule.expr = self._resolve_expr(rule.expr, rule.name)
        if "file" not in self.rules:
            raise GrammarError("BNF: missing FILE rule")

    def _resolve_expr(self, expr: tuple, rule_name: str) -> tuple:
        kind = expr[0]
        if kind in ("seq", "alt"):
            return (kind, [self._resolve_expr(e, rule_name) for e in expr[1]])
        if kind in ("opt", "rep"):
            return (kind, self._resolve_expr(expr[1], rule_name))
        if kind == "ref":
            name = expr[1]
            if name in PRIMITIVES:
                return ("prim", name)
            if name in self.rules:
                return ("ref", name)
            raise GrammarError(f"BNF: rule {rule_name!r} references unknown {name!r}")
        return expr

    @property
    def root(self) -> Rule:
        return self.rules["file"]


# ---------------------------------------------------------------------------
# Binary decoding
# ---------------------------------------------------------------------------

class _BinaryDecoder:
    def __init__(self, grammar: Grammar, data: bytes) -> None:
        self.g = grammar
        self.data = data
        self.fail_pos = -1
        self.fail_what = ""

    def _fail(self, pos: int, what: str) -> int:
        if pos >= self.fail_pos:
            self.fail_pos = pos
            self.fail_what = what
        return -1

    def match(self, expr: tuple, pos: int, end: int, out: list) -> int:
        kind = expr[0]
        if kind == "seq":
            mark = len(out)
            for sub in expr[1]:
                pos = self.match(sub, pos, end, out)
                if pos < 0:
                    del out[mark:]
                    return -1
            return pos
        if kind == "alt":
            for sub in expr[1]:
                mark = len(out)
                result = self.match(sub, pos, end, out)
                if result >= 0:
                    return result
                del out[mark:]
            return -1
        if kind == "opt":
            mark = len(out)
            result = self.match(expr[1], pos, end, out)
            if result < 0:
                del out[mark:]
                return pos
            return result
        if kind == "rep":
            result = self.match(expr[1], pos, end, out)
            if result < 0:
                return -1
            while True:
                mark = len(out)
                nxt = self.match(expr[1], result, end, out)
                if nxt < 0 or nxt == result:
                    del out[mark:]
                    return result
                result = nxt
        if kind == "ref":
            rule = self.g.rules[expr[1]]
            if rule.kind == "block":
                return self.match_block(rule, pos, end, out)
            return self.match(rule.expr, pos, end, out)
        if kind == "prim":
            return self.match_prim(expr[1], pos, end, out)
        return pos

    def match_block(self, rule: Rule, pos: int, end: int, out: list) -> int:
        data = self.data
        if pos + 9 > end:
            return self._fail(pos, f"block {rule.display_name}")
        token_id, size = struct.unpack_from("<II", data, pos)
        if token_id != rule.token_id:
            return self._fail(pos, f"block {rule.display_name}")
        content_end = pos + 8 + size
        if size < 1 or content_end > end:
            return self._fail(pos, f"block {rule.display_name} (size {size} overruns parent)")
        label_chars = data[pos + 8]
        content_start = pos + 9 + 2 * label_chars
        if content_start > content_end:
            return self._fail(pos, f"block {rule.display_name} (label overruns block)")
        label = data[pos + 9 : content_start].decode("utf-16le", errors="replace") if label_chars else None
        items: list = []
        result = self.match(rule.expr, content_start, content_end, items)
        if result < 0:
            return -1
        if result != content_end:
            return self._fail(result, f"end of {rule.display_name} ({content_end - result} bytes left)")
        out.append(Node(rule.display_name, label, items, rule.token_id))
        return content_end

    def match_prim(self, ptype: str, pos: int, end: int, out: list) -> int:
        data = self.data
        if ptype == "buffer":
            out.append(Scalar("buffer", bytes(data[pos:end])))
            return end
        if pos >= end:
            return self._fail(pos, ptype)
        if ptype == "byte":
            out.append(Scalar("byte", data[pos]))
            return pos + 1
        if ptype == "string":
            if pos + 2 > end:
                return self._fail(pos, ptype)
            chars = struct.unpack_from("<H", data, pos)[0]
            stop = pos + 2 + 2 * chars
            if stop > end:
                return self._fail(pos, f"string of {chars} characters")
            out.append(Scalar("string", data[pos + 2 : stop].decode("utf-16le", errors="replace")))
            return stop
        if pos + 4 > end:
            return self._fail(pos, ptype)
        if ptype == "float":
            value = struct.unpack_from("<f", data, pos)[0]
        elif ptype == "sint":
            value = struct.unpack_from("<i", data, pos)[0]
        else:
            value = struct.unpack_from("<I", data, pos)[0]
        out.append(Scalar(ptype, value))
        return pos + 4


def decode_binary(grammar: Grammar, payload: bytes) -> list:
    """Decode a JINX0 binary payload into a list of root Nodes."""
    if len(payload) < 16 or not payload.startswith(b"JINX0"):
        raise GrammarError("binary payload does not start with a JINX0 subheader")
    decoder = _BinaryDecoder(grammar, payload)
    out: list = []
    result = decoder.match(grammar.root.expr, 16, len(payload), out)
    if result != len(payload):
        where = decoder.fail_pos if decoder.fail_pos >= 0 else (result if result >= 0 else 16)
        raise GrammarError(
            f"binary data does not match the {grammar.file_type}{grammar.file_version} grammar "
            f"near offset 0x{where:08x}: expected {decoder.fail_what or 'end of file'}"
        )
    return out


# ---------------------------------------------------------------------------
# Text parsing (tokens produced by orzip.tokenize_s1t_ex)
# ---------------------------------------------------------------------------

def _parse_uint(text: str) -> int:
    if not re.fullmatch(r"[+-]?[0-9]+", text):
        raise ValueError(text)
    value = int(text, 10)
    if value < 0:
        value &= 0xFFFFFFFF
    if value > 0xFFFFFFFF:
        raise ValueError(text)
    return value


def _parse_sint(text: str) -> int:
    if not re.fullmatch(r"[+-]?[0-9]+", text):
        raise ValueError(text)
    value = int(text, 10)
    if not -0x80000000 <= value <= 0x7FFFFFFF:
        raise ValueError(text)
    return value


def _parse_hex(text: str, limit: int) -> int:
    body = text[2:] if text.lower().startswith("0x") else text
    if not re.fullmatch(r"[0-9A-Fa-f]+", body):
        raise ValueError(text)
    value = int(body, 16)
    if value > limit:
        raise ValueError(text)
    return value


def _parse_float(text: str) -> float:
    value = float(text)
    struct.pack("<f", value)
    return value


class _TextMatcher:
    def __init__(self, grammar: Grammar, toks: list) -> None:
        self.g = grammar
        self.toks = toks
        self.n = len(toks)
        self.fail_index = -1
        self.fail_what = ""

    def _fail(self, index: int, what: str) -> int:
        if index >= self.fail_index:
            self.fail_index = index
            self.fail_what = what
        return -1

    def _is_struct(self, index: int, char: str | None = None) -> bool:
        if index >= self.n:
            return False
        text, quoted = self.toks[index][0], self.toks[index][1]
        if quoted:
            return False
        return text in ("(", ")") if char is None else text == char

    def match(self, expr: tuple, index: int, out: list) -> int:
        kind = expr[0]
        if kind == "seq":
            mark = len(out)
            for sub in expr[1]:
                index = self.match(sub, index, out)
                if index < 0:
                    del out[mark:]
                    return -1
            return index
        if kind == "alt":
            for sub in expr[1]:
                mark = len(out)
                result = self.match(sub, index, out)
                if result >= 0:
                    return result
                del out[mark:]
            return -1
        if kind == "opt":
            mark = len(out)
            result = self.match(expr[1], index, out)
            if result < 0:
                del out[mark:]
                return index
            return result
        if kind == "rep":
            result = self.match(expr[1], index, out)
            if result < 0:
                return -1
            while True:
                mark = len(out)
                nxt = self.match(expr[1], result, out)
                if nxt < 0 or nxt == result:
                    del out[mark:]
                    return result
                result = nxt
        if kind == "ref":
            rule = self.g.rules[expr[1]]
            if rule.kind == "block":
                return self.match_block(rule, index, out)
            return self.match(rule.expr, index, out)
        if kind == "prim":
            return self.match_prim(expr[1], index, out)
        return index

    def match_block(self, rule: Rule, index: int, out: list) -> int:
        toks = self.toks
        if index >= self.n or toks[index][1] or toks[index][0].lower() != rule.lname:
            return self._fail(index, rule.display_name)
        j = index + 1
        label = None
        if self._is_struct(j, "("):
            j += 1
        elif j + 1 < self.n and not self._is_struct(j) and self._is_struct(j + 1, "("):
            label = toks[j][0]
            j += 2
        else:
            return self._fail(j, f"'(' after {rule.display_name}")
        items: list = []
        result = self.match(rule.expr, j, items)
        if result < 0:
            return -1
        if not self._is_struct(result, ")"):
            return self._fail(result, f"')' closing {rule.display_name}")
        out.append(Node(rule.display_name, label, items, rule.token_id))
        return result + 1

    def match_buffer(self, index: int, out: list) -> int:
        """Consume hex tokens up to the closing ')' of the enclosing block."""
        chunks = []
        while index < self.n and not self._is_struct(index):
            text, quoted = self.toks[index][0], self.toks[index][1]
            if quoted or not _HEX_RE.fullmatch(text):
                return self._fail(index, "hex buffer data (pairs of 0-9/a-f digits)")
            chunks.append(text)
            index += 1
        out.append(Scalar("buffer", bytes.fromhex("".join(chunks))))
        return index

    def match_prim(self, ptype: str, index: int, out: list) -> int:
        if ptype == "buffer":
            return self.match_buffer(index, out)
        if index >= self.n or self._is_struct(index):
            return self._fail(index, ptype)
        text = self.toks[index][0]
        try:
            if ptype == "string":
                value: object = text
            elif ptype == "uint":
                value = _parse_uint(text)
            elif ptype == "sint":
                value = _parse_sint(text)
            elif ptype == "dword":
                value = _parse_hex(text, 0xFFFFFFFF)
            elif ptype == "byte":
                value = _parse_hex(text, 0xFF)
            elif ptype == "float":
                value = _parse_float(text)
            elif ptype == "token":
                token_id = self.g.tokens.id(text)
                value = token_id if token_id is not None else _parse_uint(text)
            else:
                return self._fail(index, ptype)
        except (ValueError, OverflowError):
            return self._fail(index, f"{ptype} value")
        out.append(Scalar(ptype, value))
        return index + 1


def _line_of(text: str, offset: int) -> int:
    return text.count(LF, 0, offset) + 1


def parse_text(grammar: Grammar, toks: list, source_text: str = "") -> list:
    """Match tokens (text, quoted, offset) against the grammar; return root Nodes."""
    start = 0
    if toks and not toks[0][1] and toks[0][0].upper().startswith(("SIMISA", "JINX0")):
        start = 1
    body = toks[start:]
    matcher = _TextMatcher(grammar, body)
    out: list = []
    result = matcher.match(grammar.root.expr, 0, out)
    if result != len(body):
        index = matcher.fail_index if matcher.fail_index >= 0 else max(result, 0)
        if index < len(body):
            got = body[index][0]
            line = _line_of(source_text, body[index][2]) if source_text else None
            where = f"line {line}" if line else f"token {index + start}"
            raise GrammarError(f"text does not match the grammar at {where}: expected {matcher.fail_what or 'end of file'}, got {got!r}")
        raise GrammarError(f"text ended early: expected {matcher.fail_what or 'more data'}")
    return out


# ---------------------------------------------------------------------------
# Binary encoding
# ---------------------------------------------------------------------------

def _encode_scalar(scalar: Scalar) -> bytes:
    t, v = scalar.type, scalar.value
    if t == "buffer":
        return bytes(v)
    try:
        if t == "string":
            text = str(v)
            encoded = text.encode("utf-16le")
            return struct.pack("<H", len(encoded) // 2) + encoded
        if t == "byte":
            return bytes([int(v)])
        if t == "float":
            return struct.pack("<f", float(v))
        if t == "sint":
            return struct.pack("<i", int(v))
        return struct.pack("<I", int(v))
    except (struct.error, ValueError, OverflowError) as exc:
        raise GrammarError(f"{t} value out of range: {v!r}") from exc


def encode_node(node: Node) -> bytes:
    content = b"".join(encode_node(item) if isinstance(item, Node) else _encode_scalar(item) for item in node.items)
    label = node.label or ""
    label_bytes = label.encode("utf-16le")
    if len(label_bytes) // 2 > 255:
        raise GrammarError(f"label too long in {node.name}")
    record = bytes([len(label_bytes) // 2]) + label_bytes + content
    return struct.pack("<II", node.token_id, len(record)) + record


def encode_payload(grammar: Grammar, roots: list) -> bytes:
    header = ("JINX0" + grammar.file_type + grammar.file_version + "b______").encode("ascii") + CRLF.encode("ascii")
    return header + b"".join(encode_node(root) for root in roots)


# ---------------------------------------------------------------------------
# Text rendering in FFEDIT's layout
# ---------------------------------------------------------------------------

def format_float_orzip(value: float) -> str:
    return f"{value:.9g}"


def format_float_ffedit(value: float) -> str:
    """C runtime ``%g`` as printed by MSVC (three-digit exponent)."""
    text = "%g" % value
    match = re.search(r"e([+-])([0-9]+)$", text)
    if match:
        text = text[: match.start()] + "e" + match.group(1) + match.group(2).rjust(3, "0")
    return text


def scalar_text(scalar: Scalar, tokens: TokenTable, float_format=format_float_orzip) -> str:
    t, v = scalar.type, scalar.value
    if t == "float":
        return float_format(v)
    if t == "dword":
        return f"{int(v):08x}"
    if t == "byte":
        return f"{int(v):02x}"
    if t == "token":
        return tokens.name(int(v)) or str(v)
    if t == "string":
        return str(v)
    return str(v)


def _ffedit_needs_quotes(text: str) -> bool:
    if text == "":
        return True
    for ch in text:
        if ch.isspace() or ord(ch) < 32 or ord(ch) == 127 or ch in (BACKSLASH, QUOTE):
            return True
    return False


def _orzip_needs_quotes(text: str) -> bool:
    # Extra cases ORZIP's tokenizer would otherwise misread.
    if text == "+" or text.startswith(("#", "//", "/*")):
        return True
    return "(" in text or ")" in text


class _LayoutWriter:
    """Port of FFEDIT's FUN_00406100 / FUN_004062a0 / FUN_00406820."""

    def __init__(self) -> None:
        self.parts: list[str] = []

    def emit(self, text: str) -> None:
        self.parts.append(text)

    def _wrap_check(self, state: dict, n: int, indent: int) -> None:
        state["col"] += n
        if state["col"] >= WRAP_COLUMN:
            self.emit(CRLF)
            self.emit(TAB * indent)
            state["col"] = n + indent * 4

    def write_block(self, name: str, label: str | None, entries: list, indent: int) -> None:
        """entries: list of ("scalar", text, is_string) or ("block", name, label, entries)."""
        self.emit(CRLF)
        state = {"col": indent * 4}
        first = True
        had_child = False
        depth = 0
        sequence: list = [("lit", name)]
        if label is not None:
            sequence.append(("label", label))
        sequence.append(("lit", "("))
        sequence.extend(entries)
        sequence.append(("lit", ")"))
        for entry in sequence:
            if entry[0] == "block":
                self.write_block(entry[1], entry[2], entry[3], indent + 1)
                had_child = True
                continue
            if entry[0] == "hexlines":
                # ORZIP extension (no FFEDIT equivalent): one hex line per row.
                for line in entry[1]:
                    self.emit(CRLF)
                    self.emit(TAB * (indent + 1))
                    self.emit(line)
                if entry[1]:
                    had_child = True
                    state["col"] = (indent + 1) * 4 + len(entry[1][-1])
                continue
            text = entry[1]
            is_paren = entry[0] == "lit" and text in ("(", ")")
            if is_paren and text == "(":
                depth += 1
            elif is_paren and text == ")":
                depth -= 1
            self._write_item(text, indent, first, had_child, depth, state, is_paren, entry[0] == "lit" and not is_paren)
            first = False

    def _write_item(self, text: str, indent: int, first: bool, had_child: bool, depth: int, state: dict,
                    is_paren: bool, is_name: bool) -> None:
        if not first:
            if had_child and is_paren and text == ")" and depth == 0:
                self.emit(CRLF)
                state["col"] = 0
                self.emit(TAB * indent)
                state["col"] += indent * 4
            else:
                self.emit(" ")
        else:
            self.emit(TAB * indent)
            state["col"] += indent * 4
        quote = (not is_paren) and (_ffedit_needs_quotes(text) or (not is_name and _orzip_needs_quotes(text)))
        if not quote and len(text) < 0x400:
            self._wrap_check(state, len(text) + 1, indent)
            self.emit(text)
            return
        self._write_quoted(text, indent, state)

    def _write_quoted(self, text: str, indent: int, state: dict) -> None:
        limit = 0x3F8 - indent * 4
        if limit < 0x101:
            limit = 0x100
        remaining = text
        first_chunk = True
        while True:
            seen_break = False
            newline_mode = False
            chunk_newline = False
            escaped_len = 0
            raw_index = 0
            break_pos = 0
            take = 0
            ended = False
            while True:
                if raw_index >= len(remaining):
                    take = raw_index
                    ended = True
                    break
                ch = remaining[raw_index]
                count_base = escaped_len
                take = break_pos
                if ch == " " or ch == LF or (not newline_mode and ch == TAB):
                    seen_break = True
                    if ch == LF:
                        chunk_newline = True
                        newline_mode = True
                        count_base = escaped_len + 1
                elif seen_break:
                    take = raw_index
                    if newline_mode:
                        break
                escaped_len = count_base + 1
                if ch in (TAB, QUOTE, BACKSLASH):
                    escaped_len = count_base + 2
                raw_index += 1
                break_pos = take
                if escaped_len >= limit:
                    break
            if not ended and take == 0:
                take = min((limit * 3) // 4, len(remaining))
            chunk = remaining[:take]
            escaped = []
            for ch in chunk:
                if ch == TAB:
                    escaped.append(BACKSLASH + "t")
                elif ch == LF:
                    escaped.append(BACKSLASH + "n")
                elif ch == CR:
                    # FFEDIT drops CR here; ORZIP keeps it so text stays lossless.
                    escaped.append(ch)
                elif ch == QUOTE:
                    escaped.append(BACKSLASH + QUOTE)
                elif ch == BACKSLASH:
                    escaped.append(BACKSLASH + BACKSLASH)
                else:
                    escaped.append(ch)
            body = "".join(escaped)
            self._wrap_check(state, len(body) + 4, indent)
            if not first_chunk:
                self.emit(TAB * (indent + 1))
            self.emit(QUOTE + body + QUOTE)
            remaining = remaining[take:]
            if remaining:
                self.emit("+")
            if chunk_newline:
                self.emit(CRLF)
            first_chunk = False
            if not remaining:
                return


def _entries_from_node(node: Node, tokens: TokenTable, float_format) -> list:
    entries = []
    for item in node.items:
        if isinstance(item, Node):
            entries.append(("block", item.name, item.label, _entries_from_node(item, tokens, float_format)))
        elif item.type == "buffer":
            digits = bytes(item.value).hex()
            entries.append(("hexlines", [digits[i : i + BUFFER_HEX_LINE] for i in range(0, len(digits), BUFFER_HEX_LINE)]))
        else:
            entries.append(("scalar", scalar_text(item, tokens, float_format)))
    return entries


def render_entries(subheader_text: str, roots: list) -> str:
    """roots: list of (name, label, entries) using the entry format of _LayoutWriter."""
    writer = _LayoutWriter()
    writer.emit("SIMISA@@@@@@@@@@" + subheader_text + CRLF)
    for name, label, entries in roots:
        writer.write_block(name, label, entries, 0)
    writer.emit(CRLF)
    return "".join(writer.parts)


def render_text(grammar: Grammar, roots: list, float_format=format_float_orzip) -> str:
    subheader = "JINX0" + grammar.file_type + grammar.file_version + "t______"
    rendered = [(root.name, root.label, _entries_from_node(root, grammar.tokens, float_format)) for root in roots]
    return render_entries(subheader, rendered)


# ---------------------------------------------------------------------------
# Grammar registry
# ---------------------------------------------------------------------------

_GRAMMAR_CACHE: dict[str, Grammar] = {}


def grammar_for(file_type: str, file_version: str, defs_module=None) -> Grammar | None:
    key = file_type + file_version
    if key in _GRAMMAR_CACHE:
        return _GRAMMAR_CACHE[key]
    if defs_module is None:
        import orzip_defs as defs_module  # type: ignore
    sources = {
        "w0": getattr(defs_module, "WORLD_BNF_SOURCE", None),
        "s1": getattr(defs_module, "SHAPE_BNF_SOURCE", None),
        "t6": getattr(defs_module, "TERRAIN_BNF_SOURCE", None),
    }
    source = sources.get(key)
    if source is None:
        return None
    grammar = Grammar(source, TokenTable(defs_module))
    if grammar.file_type != file_type or grammar.file_version != file_version:
        raise GrammarError(f"embedded BNF for {key} declares {grammar.file_type}{grammar.file_version}")
    _GRAMMAR_CACHE[key] = grammar
    return grammar
