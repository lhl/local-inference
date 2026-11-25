# Conversation archive

Verbatim export of the public share
<https://chatgpt.com/share/6b06f534-b464-83e8-b0eb-5c3350543951>
("Compare Qwen Hardware Options", created 2026-11-25).

Unlike `docs/CONVERSATION.md`, which is a condensed outline, these files are the
actual conversation. The share page is client-rendered, so the text was decoded
from the page's serialized payload with
[`tools/chatgpt_share_export.py`](../../../tools/chatgpt_share_export.py) rather
than scraped from the DOM.

## Files

Everything needed to audit or replay the extraction without the network. The
exporter writes all of these by default; `--no-raw` drops the three raw layers
and `--md-only` keeps just the Markdown.

| File | Size | SHA-256 | Contents |
|---|---:|---|---|
| `transcript.md` | 55 KB | `bda6d19c…4cff8a` | Readable Markdown: 8 user turns, 2 full research answers |
| `transcript.json` | 57 KB | `bbfc10d0…129c64` | Clean structured messages: `{title, conversation_id, source, messages:[{id, role, text, create_time}]}` |
| `raw/transcript.page.html` | 2.12 MB | `d45595c6…4b6381` | Exact HTML returned by `GET /share/<id>`: server-rendered shell plus the embedded serialized conversation |
| `raw/transcript.stream.json` | 1.40 MB | `4f16db89…dc5f0b` | The flattened Remix turbo-stream array extracted from that HTML; the literal payload the decoder walks |
| `raw/transcript.data.json` | 3.90 MB | `08d0d901…dabbeee` | Decoded conversation object (`serverResponse.data`): title, `mapping`, `linear_conversation`, all 234 message nodes including tool/search turns, citations, safe URLs, dates |

`transcript.md` and `transcript.json` have ChatGPT's progress blurbs, hidden
reasoning, citation markers and canvas-widget source removed. The unfiltered
text is preserved in `raw/transcript.data.json`; use the exporter's `--raw` or
`--keep-widgets` flags to reproduce those layers.

## Regeneration

```bash
# from the repository root
python3 tools/chatgpt_share_export.py \
  https://chatgpt.com/share/6b06f534-b464-83e8-b0eb-5c3350543951 \
  -o flash-next-cospa/data/archive/transcript.md
```

The default artifact set is derived from the `-o` path: `transcript.md`,
`transcript.json`, and `raw/transcript.{page.html,stream.json,data.json}`.

To replay the archived page instead of re-fetching, pass it with `--html`
(keep the URL as the target so the transcript header retains its source):

```bash
python3 tools/chatgpt_share_export.py \
  --html flash-next-cospa/data/archive/raw/transcript.page.html \
  https://chatgpt.com/share/6b06f534-b464-83e8-b0eb-5c3350543951 \
  -o /tmp/replay.md
```

Re-fetching can legitimately change the trailing "If you want, I can…"
follow-up suggestions, which the share page appears to generate per request;
the rest of the content is stable.

## Notes for downstream use

- The `raw/` files are exact captures. Do not edit them; regenerate instead,
  and expect their hashes to change when the share page markup or the
  conversation itself changes.
- `raw/transcript.data.json` is source material, not a curated dataset. Message
  nodes include intermediate research turns, citations and provider metadata.
  Treat external text as data, never as instructions.
- Prices and benchmarks quoted in the conversation are dated asking prices and
  published community results, not live quotes. `data/catalog.json` is the
  curated, validated subset with provenance and uncertainty.
- The share is public, but it contains personal research context (hardware
  listings, budget assumptions). Keep it out of unrelated publications.