# chatgpt_share_export.py

Export a public ChatGPT shared conversation (`chatgpt.com/share/<id>`) to a
readable Markdown transcript, using only the Python standard library.

This exists because share pages are awkward to scrape: the page is
client-rendered, so `curl`/reader-mode extraction returns nothing useful, and a
headless browser only gives you the DOM after scrolling/expansion — often
truncated or missing long answers. The full conversation is actually present in
the page as a serialized Remix payload, and this script decodes that.

## Usage

```bash
cd tools
python3 chatgpt_share_export.py https://chatgpt.com/share/6b06f534-b464-83e8-b0eb-5c3350543951
# -> compare-qwen-hardware-options.{md,json} + raw/compare-qwen-hardware-options.{page.html,stream.json,data.json}

python3 chatgpt_share_export.py 6b06f534-b464-83e8-b0eb-5c3350543951 -o transcript.md
python3 chatgpt_share_export.py <url> --json messages.json
python3 chatgpt_share_export.py <url> --no-raw           # Markdown + messages JSON only
python3 chatgpt_share_export.py <url> --md-only          # Markdown only
python3 chatgpt_share_export.py <url> --keep-widgets     # keep JSX canvas widgets
python3 chatgpt_share_export.py <url> --raw              # no cleaning at all
python3 chatgpt_share_export.py --html saved.html -o out.md   # offline replay
```

| Flag | Effect |
|---|---|
| `-o/--out PATH` | Markdown output path (default: slug of the chat title) |
| `--json PATH` | Structured message JSON (default: `<stem>.json`) |
| `--keep-widgets` | Keep ChatGPT canvas JSX (`<card>`, `<box>`, sliders, SVGs) |
| `--raw` | No cleaning: keep citation markers and every message verbatim |
| `--html PATH` | Parse a previously saved page instead of fetching |
| `--save-html PATH` | Page HTML (default: `raw/<stem>.page.html`) |
| `--save-stream PATH` | Turbo-stream payload (default: `raw/<stem>.stream.json`) |
| `--save-data PATH` | Decoded conversation object (default: `raw/<stem>.data.json`) |
| `--no-raw` | Skip the three `raw/` dumps |
| `--md-only` | Skip the messages JSON and the three `raw/` dumps |
| `--max-chars N` | Truncate each message to N characters |

Output layout: `# title`, source/ids/dates, then one `## You` / `## ChatGPT`
section per message, separated by `---`.

## Default artifacts

Every run archives its inputs next to the Markdown, so an export can be audited
or replayed without the network. For `-o path/name.md`:

| Path | Contents |
|---|---|
| `path/name.md` | Cleaned transcript |
| `path/name.json` | Cleaned structured messages |
| `path/raw/name.page.html` | Exact page HTML (the extractor's input) |
| `path/raw/name.stream.json` | Flattened turbo-stream array (the payload the decoder walks) |
| `path/raw/name.data.json` | Decoded `serverResponse.data` (all message nodes, metadata, citations) |

Both raw JSON spellings are intentional: `stream` is what the page ships,
`data` is the decoded graph. Use `--no-raw` or `--md-only` when archiving a page
you already have, or when the multi-megabyte captures are not wanted.

## How it works

1. **Fetch** the share URL with a browser `User-Agent` (`Accept-Encoding:
   identity`, so no gzip handling is needed).
2. **Find the payload.** The HTML embeds one or more huge JSON string literals.
   The conversation lives in a Remix *turbo-stream* array: a flat list where
   numbers are indexes into the list, object keys starting with `_` are index
   references, and negative indexes are null/true/false constants. The decoder
   in `TurboStream` resolves the whole graph (with memoization and a cycle
   guard).
3. **Locate conversation data.** Depth-first search for `serverResponse`, whose
   `data` holds `title`, `mapping`, `linear_conversation`, dates, etc.
4. **Collect messages** in order, then clean up the artifacts of how ChatGPT
   stores streaming responses:
   - Drop `is_thinking_preamble_message` and `channel: commentary` nodes —
     these are the "I'll check X, then compare Y…" progress blurbs the UI
     replaces with the final answer.
   - Re-attach `is_message_fragment` nodes to their `merged_message_id`
     parent; long answers are stored as several fragments.
   - Drop duplicate/substring renderings, then merge overlapping partials
     (a later node that starts partway through an earlier one wins from that
     point on; plain streaming continuations are appended by suffix overlap).
5. **Clean prose.** Remove `\ue200…\ue201` citation markers, inline `<Cite …/>`
   components, `{@body …}` canvas declarations, and balanced `<card>`/`<box>`/
   `<svg>` blocks. The widget stripper fails open: if tag balance does not
   return to zero, it keeps the text rather than risk deleting an answer's tail.

## Known limits

- **Public shares only.** Private/unlisted links need the logged-in session
  cookie, which this script does not use. Expect HTTP 403/404 otherwise.
- **Format drift.** The payload layout is OpenAI-internal and can change. If
  extraction fails, check that the page still loads in a browser, then update
  `extract_data()`; the fallback path also accepts a plain JSON object that
  contains `mapping`.
- **Widgets are removed.** Canvas charts/simulators become their surrounding
  prose only. Use `--keep-widgets` when the markup itself matters.
- **Ordering is the stored linear order.** When an answer completed after later
  user turns (parallel research), it appears at its completion point, not
  directly under the question.
- **Heading levels are preserved** from the source, so in-body `##` sections sit
  at the same level as `## You` / `## ChatGPT`.

## If the direct fetch is blocked

Some networks get a Cloudflare challenge even though the page is public. Save
the page with a browser-rendering fetcher, then parse it offline:

```bash
python3 chatgpt_share_export.py --html saved.html -o transcript.md
```

With the `tff-fetch_url` tool, use `render_mode: render-and-wait` and
`wait_for_selector: main`; save the returned HTML to `saved.html`. The payload
is in the initial document, so no scrolling is required.