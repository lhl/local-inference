#!/usr/bin/env python3
"""Export a public ChatGPT shared conversation to Markdown.

ChatGPT share pages are client-rendered, but the page ships the whole
conversation inside a serialized Remix "turbo-stream" payload.  That payload is
a flat JSON array with index references, so ordinary HTML/JSON scraping fails.
This script finds and decodes that payload, then writes a readable transcript.

Usage:
    python3 chatgpt_share_export.py https://chatgpt.com/share/<id>
    python3 chatgpt_share_export.py <id> -o transcript.md
    python3 chatgpt_share_export.py <url> --json messages.json --raw

Only stdlib is required.  Public ("Anyone with the link") shares work; private
shares require the logged-in session cookie, which this script does not handle.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.request

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36"
)

# Remix turbo-stream constants used by ChatGPT's payload encoding.
CONSTANTS = {-1: None, -2: None, -3: None, -4: None, -5: None, -6: True, -7: False}

# Invisible markers ChatGPT wraps around inline citation/widget payloads.
CITATION_RE = re.compile(r"\ue200.*?\ue201", re.S)
WIDGET_BODY_RE = re.compile(r"^\{@body\b.*$", re.M)
WIDGET_BLOCK_TAGS = ("card", "box", "svg")
INLINE_JSX_RE = re.compile(r"<[A-Z][\w.]*[^<>\n]*/>")


# --------------------------------------------------------------------------
# Fetching
# --------------------------------------------------------------------------

def normalize_url(arg: str) -> str:
    if arg.startswith("http://") or arg.startswith("https://"):
        return arg
    if re.fullmatch(r"[0-9a-fA-F-]{20,}", arg):
        return f"https://chatgpt.com/share/{arg}"
    raise SystemExit(f"Not a URL or share id: {arg}")


def fetch_html(url: str, timeout: float = 45.0) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": UA,
            "Accept": "text/html,application/xhtml+xml",
            "Accept-Language": "en-US,en;q=0.9",
            # Keep the body uncompressed so no zlib handling is needed.
            "Accept-Encoding": "identity",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            charset = resp.headers.get_content_charset() or "utf-8"
            return resp.read().decode(charset, errors="replace")
    except urllib.error.HTTPError as exc:
        hint = ""
        if exc.code in (401, 403, 404):
            hint = (
                "\nThe share may be private/deleted, or the request was blocked. "
                "Try opening the link in a browser first."
            )
        raise SystemExit(f"HTTP {exc.code} fetching {url}{hint}") from exc
    except urllib.error.URLError as exc:
        raise SystemExit(f"Network error fetching {url}: {exc.reason}") from exc


# --------------------------------------------------------------------------
# Payload discovery
# --------------------------------------------------------------------------

def long_string_literals(html: str, min_len: int = 20_000):
    """Yield decoded JSON string literals of at least min_len characters."""
    pattern = re.compile(r'"((?:[^"\\]|\\.){' + str(min_len) + r',})"')
    for match in pattern.finditer(html):
        try:
            yield json.loads('"' + match.group(1) + '"')
        except json.JSONDecodeError:
            continue


class TurboStream:
    """Decoder for Remix's flattened turbo-stream array.

    The array holds primitive values, while numbers elsewhere are indexes into
    it and object keys beginning with "_" are themselves index references.
    Negative indexes are constants (null/true/false).
    """

    def __init__(self, data: list):
        self.data = data
        self.memo: dict[int, object] = {}
        self.active: set[int] = set()

    def resolve(self, value):
        if isinstance(value, bool):
            return value
        if isinstance(value, int):
            return self._at(value)
        if isinstance(value, dict):
            out = {}
            for key, val in value.items():
                real_key = self._at(int(key[1:])) if key.startswith("_") else key
                out[real_key] = self.resolve(val)
            return out
        if isinstance(value, list):
            return [self.resolve(item) for item in value]
        return value

    def _at(self, index: int):
        if index < 0:
            return CONSTANTS.get(index)
        if index in self.memo:
            return self.memo[index]
        if index in self.active:
            return None  # cycle guard
        if index >= len(self.data):
            return None
        self.active.add(index)
        result = self.resolve(self.data[index])
        self.active.discard(index)
        self.memo[index] = result
        return result


def find_server_response(node, seen=None):
    """Depth-first search for the dict holding the conversation data."""
    if seen is None:
        seen = set()
    if isinstance(node, dict):
        if id(node) in seen:
            return None
        seen.add(id(node))
        if isinstance(node.get("serverResponse"), dict):
            return node["serverResponse"]
        if "mapping" in node and "title" in node:
            return {"data": node}
        for value in node.values():
            found = find_server_response(value, seen)
            if found:
                return found
    elif isinstance(node, list):
        if id(node) in seen:
            return None
        seen.add(id(node))
        for value in node:
            found = find_server_response(value, seen)
            if found:
                return found
    return None


def extract_data(html: str, return_stream: bool = False):
    """Extract the conversation data dict from a share page's HTML.

    With return_stream, also returns the flattened turbo-stream array (the raw
    payload the page ships), or None when the fallback JSON path was used.
    """
    candidates = list(long_string_literals(html))
    if not candidates:
        raise SystemExit(
            "No serialized payload found. The share may be private, or the page "
            "format changed. Open it in a browser to confirm, then see README.md "
            "for the browser-render fallback."
        )

    # Preferred: the flattened turbo-stream array.
    for text in sorted(candidates, key=len, reverse=True):
        stripped = text.lstrip()
        if not stripped.startswith("[{"):
            continue
        try:
            array = json.loads(stripped)
        except json.JSONDecodeError:
            continue
        if not isinstance(array, list):
            continue
        stream = TurboStream(array)
        root = stream.resolve(0)
        server_response = find_server_response(root)
        if server_response:
            data = server_response.get("data") or server_response
            if isinstance(data, dict) and data.get("mapping"):
                return (data, array) if return_stream else data

    # Fallback: a plain JSON object that already contains the conversation.
    for text in sorted(candidates, key=len, reverse=True):
        if '"mapping"' not in text:
            continue
        try:
            obj = json.loads(text)
        except json.JSONDecodeError:
            continue
        server_response = find_server_response(obj)
        if server_response:
            data = server_response.get("data") or server_response
            if isinstance(data, dict) and data.get("mapping"):
                return (data, None) if return_stream else data

    raise SystemExit("Found a payload but could not locate conversation data in it.")


# --------------------------------------------------------------------------
# Message extraction
# --------------------------------------------------------------------------

def message_text(message: dict) -> str:
    parts = (message.get("content") or {}).get("parts") or []
    chunks = []
    for part in parts:
        if isinstance(part, str):
            chunks.append(part)
        elif isinstance(part, dict):
            for key in ("text", "content"):
                if isinstance(part.get(key), str):
                    chunks.append(part[key])
                    break
    return "".join(chunks).strip()


def is_visible(message: dict) -> bool:
    meta = message.get("metadata") or {}
    role = (message.get("author") or {}).get("role")
    if meta.get("is_visually_hidden_from_conversation"):
        return False
    if (message.get("content") or {}).get("content_type") in (
        "thoughts",
        "reasoning_recap",
        "model_editable_context",
        "user_editable_context",
    ):
        return False
    if role not in ("user", "assistant", "system"):
        return False
    # "I'll check X and compare Y..." progress previews, replaced by the answer.
    if meta.get("is_thinking_preamble_message"):
        return False
    if role == "assistant" and message.get("channel") == "commentary":
        return False
    return True


def ordered_messages(data: dict) -> list[dict]:
    """Return messages in conversation order."""
    linear = data.get("linear_conversation") or []
    if linear:
        return [item["message"] for item in linear if item.get("message")]

    mapping = data.get("mapping") or {}
    node_id = data.get("current_node")
    chain = []
    while node_id and node_id in mapping:
        node = mapping[node_id]
        if node.get("message"):
            chain.append(node["message"])
        node_id = node.get("parent")
    return list(reversed(chain))


def merge_overlapping(earlier: str, later: str) -> str:
    """Combine two partial renderings of the same answer.

    ChatGPT sometimes stores the final answer as several nodes: a first chunk
    (sections 1-N) and a later regeneration (sections k-M).  When the later
    chunk's opening already appears in the earlier one, the later version wins
    from that point on.
    """
    if not earlier:
        return later
    if not later:
        return earlier
    if later in earlier:
        return earlier
    if earlier in later:
        return later

    window = min(200, len(later))
    pos = earlier.find(later[:window])
    if pos > 0:
        return earlier[:pos] + later

    # Plain suffix/prefix overlap (streaming continuation).
    max_overlap = min(len(earlier), len(later), 4000)
    for size in range(max_overlap, 199, -1):
        if earlier.endswith(later[:size]):
            return earlier + later[size:]
    return earlier + "\n\n" + later


def collect_messages(data: dict) -> list[dict]:
    """Group visible messages into a clean user/assistant transcript."""
    raw = ordered_messages(data)

    # Long answers are sometimes split into fragments that the UI merges back
    # into one bubble (metadata.merged_message_id).
    fragments: dict[str, list[str]] = {}
    fragment_ids: set[int] = set()
    for message in raw:
        meta = message.get("metadata") or {}
        target = meta.get("merged_message_id")
        if meta.get("is_message_fragment") and target:
            fragments.setdefault(target, []).append(message_text(message))
            fragment_ids.add(id(message))

    entries = []
    for message in raw:
        if id(message) in fragment_ids or not is_visible(message):
            continue
        role = (message.get("author") or {}).get("role")
        text = message_text(message)
        for fragment in fragments.get(message.get("id") or "", []):
            text = merge_overlapping(text, fragment)
        if not text:
            continue
        entries.append(
            {
                "id": message.get("id"),
                "role": role,
                "text": text,
                "create_time": message.get("create_time"),
            }
        )

    # Split into turns that start at each user message.
    turns: list[list[dict]] = []
    for entry in entries:
        if entry["role"] == "user" or not turns:
            turns.append([])
        turns[-1].append(entry)

    cleaned: list[dict] = []
    for turn in turns:
        users = [e for e in turn if e["role"] == "user"]
        assistants = [e for e in turn if e["role"] == "assistant"]
        systems = [e for e in turn if e["role"] == "system"]

        # Drop duplicate / substring renderings of the same text.
        unique: list[dict] = []
        for entry in assistants:
            if any(entry["text"] in other["text"] for other in assistants if other is not entry):
                continue
            if any(entry["text"] == other["text"] for other in unique):
                continue
            unique.append(entry)

        unique.sort(key=lambda e: e["create_time"] or 0)
        combined = ""
        for entry in unique:
            combined = merge_overlapping(combined, entry["text"])

        cleaned.extend(users)
        if combined:
            cleaned.append({"id": None, "role": "assistant", "text": combined, "create_time": None})
        cleaned.extend(systems)
    return cleaned


# --------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------

def strip_widget_blocks(text: str) -> str:
    """Remove ChatGPT canvas UI source, keeping the prose around it.

    Answers that contain an interactive widget mix prose with JSX-ish markup and
    `{@body ...}` declarations.  Block tags are tracked by depth so nested
    widgets disappear without cutting the following paragraphs.
    """
    if not any(token in text for token in ("{@body", "<card", "<box", "<svg")):
        return text

    opening = re.compile(r"<(" + "|".join(WIDGET_BLOCK_TAGS) + r")\b")
    closing = re.compile(r"</(" + "|".join(WIDGET_BLOCK_TAGS) + r")>")
    self_closing = re.compile(r"<[A-Za-z][\w-]*\b[^<]*?/>")

    def delta(line: str) -> int:
        # Strip self-closing tags first: widget attributes contain "=>" and
        # template literals with ">", which naive "<...>" matching mishandles.
        line = self_closing.sub("", line)
        return len(opening.findall(line)) - len(closing.findall(line))

    kept: list[str] = []
    depth = 0
    for line in text.splitlines():
        stripped = line.strip()
        if depth == 0:
            if stripped.startswith("{@body"):
                continue
            if opening.match(stripped):
                depth = max(0, delta(stripped))
                continue
        else:
            depth = max(0, depth + delta(stripped))
            continue
        kept.append(line)

    # Unbalanced markup means we cannot trust the removal; fail open instead of
    # dropping the rest of the answer.
    if depth != 0:
        return WIDGET_BODY_RE.sub("", text)
    return "\n".join(kept)


def clean_text(text: str, keep_widgets: bool = False) -> str:
    text = CITATION_RE.sub("", text)
    text = INLINE_JSX_RE.sub("", text)
    if not keep_widgets:
        text = WIDGET_BODY_RE.sub("", text)
        text = strip_widget_blocks(text)
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def slugify(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return slug or "chatgpt-share"


def render_markdown(data: dict, url: str, messages: list[dict], raw: bool = False) -> str:
    title = data.get("title") or "ChatGPT conversation"
    created = data.get("create_time")
    created_str = (
        dt.datetime.fromtimestamp(created, dt.timezone.utc).strftime("%Y-%m-%d")
        if isinstance(created, (int, float))
        else "unknown"
    )
    lines = [
        f"# {title}",
        "",
        f"Source: {url}  ",
        f"Conversation: {data.get('conversation_id', 'unknown')}  ",
        f"Created: {created_str}  ",
        f"Exported: {dt.date.today().isoformat()}",
        "",
        "Public ChatGPT share, extracted from the page's serialized payload."
        + ("" if raw else " Citation markers, hidden reasoning, and canvas widget"
           " source removed; prose otherwise unedited."),
        "",
        "---",
        "",
    ]
    for entry in messages:
        who = {"user": "You", "assistant": "ChatGPT", "system": "System"}[entry["role"]]
        lines.append(f"## {who}")
        lines.append("")
        lines.append(entry["text"])
        lines.append("")
        lines.append("---")
        lines.append("")
    return "\n".join(lines)


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Export a public ChatGPT shared conversation to Markdown."
    )
    parser.add_argument("target", nargs="?", help="Share URL or bare share id")
    parser.add_argument("-o", "--out", help="Markdown output path")
    parser.add_argument("--json", metavar="PATH", help="Structured message JSON path (default: alongside Markdown)")
    parser.add_argument("--raw", action="store_true", help="Keep citation markers and widget source")
    parser.add_argument("--keep-widgets", action="store_true", help="Keep JSX widget blocks")
    parser.add_argument("--html", metavar="PATH", help="Read page HTML from a saved file instead of the network")
    parser.add_argument("--save-html", metavar="PATH", help="Page HTML path (default: raw/<stem>.page.html)")
    parser.add_argument("--save-stream", metavar="PATH", help="Turbo-stream payload path (default: raw/<stem>.stream.json)")
    parser.add_argument("--save-data", metavar="PATH", help="Decoded conversation path (default: raw/<stem>.data.json)")
    parser.add_argument("--no-raw", action="store_true", help="Skip the page/stream/data raw dumps")
    parser.add_argument("--md-only", action="store_true", help="Write only the Markdown transcript")
    parser.add_argument(
        "--max-chars",
        type=int,
        default=0,
        help="Truncate each message to N characters (0 = no limit)",
    )
    args = parser.parse_args()

    if args.html:
        html = open(args.html, encoding="utf-8", errors="replace").read()
        url = normalize_url(args.target) if args.target else f"file://{args.html}"
    else:
        if not args.target:
            parser.error("a share URL or id is required unless --html is given")
        url = normalize_url(args.target)
        html = fetch_html(url)

    data, stream = extract_data(html, return_stream=True)
    messages = collect_messages(data)

    if args.raw:
        for entry in messages:
            entry["text"] = entry["text"].strip()
    else:
        for entry in messages:
            entry["text"] = clean_text(entry["text"], keep_widgets=args.keep_widgets)
    if args.max_chars:
        for entry in messages:
            if len(entry["text"]) > args.max_chars:
                entry["text"] = entry["text"][: args.max_chars] + "…"

    markdown = render_markdown(data, url, messages, raw=args.raw)
    out_path = args.out or f"{slugify(data.get('title') or 'chatgpt-share')}.md"
    stem, _ = os.path.splitext(out_path)
    stem = stem or out_path
    base_dir = os.path.dirname(out_path) or "."
    raw_dir = os.path.join(base_dir, "raw")
    raw_stem = os.path.basename(stem)

    def dump(path, payload, indent=None):
        directory = os.path.dirname(path)
        if directory:
            os.makedirs(directory, exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            if isinstance(payload, str):
                handle.write(payload)
            else:
                json.dump(payload, handle, indent=indent, separators=None if indent else (",", ":"), ensure_ascii=False)
        return path

    # Default artifact set: Markdown + structured messages + the three raw layers.
    dump(out_path, markdown)
    written = [out_path]

    json_path = args.json
    if json_path is None and not args.md_only:
        json_path = f"{stem}.json"
    if json_path:
        dump(
            json_path,
            {
                "title": data.get("title"),
                "conversation_id": data.get("conversation_id"),
                "source": url,
                "messages": messages,
            },
            indent=2,
        )
        written.append(json_path)

    if args.md_only or args.no_raw:
        page_path = args.save_html
        stream_path = args.save_stream
        data_path = args.save_data
    else:
        page_path = args.save_html or os.path.join(raw_dir, raw_stem + ".page.html")
        stream_path = args.save_stream
        data_path = args.save_data or os.path.join(raw_dir, raw_stem + ".data.json")
        if stream is not None and stream_path is None:
            stream_path = os.path.join(raw_dir, raw_stem + ".stream.json")

    if page_path:
        dump(page_path, html)
        written.append(page_path)
    if stream_path and stream is not None:
        dump(stream_path, stream)
        written.append(stream_path)
    if data_path:
        dump(data_path, data)
        written.append(data_path)

    users = sum(1 for m in messages if m["role"] == "user")
    assistants = sum(1 for m in messages if m["role"] == "assistant")
    print(
        f"{out_path}: {users} user / {assistants} assistant messages, "
        f"{len(markdown):,} chars",
        file=sys.stderr,
    )
    for path in written[1:]:
        print(f"  + {path} ({os.path.getsize(path):,} bytes)", file=sys.stderr)


if __name__ == "__main__":
    main()