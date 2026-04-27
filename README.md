# acmicpc_code_downloader

Automatically downloads your accepted submissions from [acmicpc.net](https://www.acmicpc.net) and organizes them by problem number.

## Output structure

```
solutions/
├── 1000/
│   ├── 1000.py                # latest accepted submission
│   └── 1000_25691636.cpp      # earlier unique implementation
├── 1001/
│   └── 1001.cpp
└── 2557/
    └── 2557.java
```

Per problem: the most recent accepted submission keeps the bare name, and any older unique implementations (different source) are saved with their submission ID. Byte-identical duplicates are skipped.

## Setup

```bash
# 1. Create and activate a virtual environment
python3 -m venv .venv && source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set your username
cp .env.example .env          # already has your username if you filled in .env.example

# 4. Export cookies (see Tips below) and save as cookies.txt
```

## Usage

```bash
python3 main.py
```

| Option | Default | Description |
|--------|---------|-------------|
| `-u`, `--username` | `$ACMICPC_USERNAME` | Your acmicpc.net username |
| `-c`, `--cookies` | `cookies.txt` | Path to Netscape-format cookies file |
| `-o`, `--output` | `solutions/` | Output directory |
| `-d`, `--delay` | `1.0` | Seconds between requests |

## Tips

### Exporting cookies via F12 DevTools
1. Log in to [acmicpc.net](https://www.acmicpc.net) in your browser.
2. Press **F12** to open DevTools → go to the **Network** tab.
3. Refresh the page, then click any request to `acmicpc.net`.
4. In the **Request Headers** panel, find the `Cookie:` line.
5. Copy the entire value (looks like `OnlineJudge=xxx; _ga=xxx; ...`).
6. Paste it into a file named `cookies.txt` in this directory.

> `cookies.txt` is gitignored so your session is never committed.

### Cookies expire
acmicpc.net sessions expire after some time. If you get a "Redirected to login" error, just export `cookies.txt` again from your browser.

### Slow it down if you get rate-limited
The default delay is 1 second per request. If you hit errors or get temporarily blocked, increase it:
```bash
python3 main.py --delay 2.0
```

### Already-downloaded files are skipped
Re-running the script is safe — submissions whose target file already exists are skipped without re-fetching, and any newly fetched source whose content matches an existing file in the same problem directory is treated as a duplicate. Use this to incrementally sync new solves.

### Unknown language warning
If you see `[WARN] unknown language '...'`, the file is saved as `.txt`. Open an issue or add the language to `LANG_EXT` in `downloader.py`.

### Change the output directory
```bash
python3 main.py --output ../my_solutions
```

## License

MIT License. See [LICENSE](LICENSE) for details.

This software is provided "as is", without warranty of any kind. The author is not liable for any damages or issues arising from its use.
