import hashlib
import re
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://www.acmicpc.net"

LANG_EXT = {
    "C": ".c",
    "C90": ".c",
    "C99": ".c",
    "C11": ".c",
    "C2x": ".c",
    "C (Clang)": ".c",
    "C90 (Clang)": ".c",
    "C99 (Clang)": ".c",
    "C11 (Clang)": ".c",
    "C2x (Clang)": ".c",
    "C++": ".cpp",
    "C++11": ".cpp",
    "C++14": ".cpp",
    "C++17": ".cpp",
    "C++20": ".cpp",
    "C++ (Clang++)": ".cpp",
    "C++11 (Clang++)": ".cpp",
    "C++14 (Clang++)": ".cpp",
    "C++17 (Clang++)": ".cpp",
    "C++20 (Clang++)": ".cpp",
    "Java": ".java",
    "Java (OpenJDK)": ".java",
    "Java 8": ".java",
    "Java 11": ".java",
    "Java 15": ".java",
    "Java 21": ".java",
    "Python 2": ".py",
    "Python 3": ".py",
    "PyPy2": ".py",
    "PyPy3": ".py",
    "Ruby": ".rb",
    "Kotlin": ".kt",
    "Kotlin (Native)": ".kt",
    "Swift": ".swift",
    "Go": ".go",
    "Rust": ".rs",
    "Rust 2015": ".rs",
    "Rust 2018": ".rs",
    "Rust 2021": ".rs",
    "C#": ".cs",
    "C# (Mono)": ".cs",
    "C# (.NET)": ".cs",
    "Node.js": ".js",
    "TypeScript": ".ts",
    "PHP": ".php",
    "Scala": ".scala",
    "Haskell": ".hs",
    "Pascal": ".pas",
    "Perl": ".pl",
    "R": ".r",
    "Bash": ".sh",
    "F#": ".fs",
    "F# (Mono)": ".fs",
    "Lua": ".lua",
    "OCaml": ".ml",
    "Brainfuck": ".bf",
    "D": ".d",
    "Julia": ".jl",
    "Clojure": ".clj",
    "Erlang": ".erl",
    "Nim": ".nim",
    "Elixir": ".ex",
    "Crystal": ".cr",
    "COBOL": ".cob",
    "Fortran": ".f90",
    "Assembly (32bit)": ".asm",
    "Assembly (64bit)": ".asm",
    "Prolog": ".pl",
    "Scheme": ".scm",
    "Ada": ".ada",
    "LLVM IR": ".ll",
    "Visual Basic .NET": ".vb",
    "Whitespace": ".ws",
    "Tcl": ".tcl",
    "sed": ".sed",
    "awk": ".awk",
    "Pike": ".pike",
    "아희": ".aheui",
    "SystemVerilog": ".sv",
    "Lean 4": ".lean",
}


class ACMICPCDownloader:
    def __init__(self, username: str, cookies_path: str, output_dir: str, delay: float):
        self.username = username
        self.output_dir = Path(output_dir)
        self.delay = delay
        self.session = requests.Session()
        self.session.headers["User-Agent"] = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
        self._load_cookies(cookies_path)

    def _load_cookies(self, path: str):
        if not Path(path).exists():
            raise FileNotFoundError(
                f"'{path}' not found.\n"
                "See README.md for instructions on how to export your cookies from F12 DevTools."
            )
        content = Path(path).read_text(encoding="utf-8").strip()
        for part in content.split(";"):
            name, _, value = part.strip().partition("=")
            if name:
                self.session.cookies.set(name.strip(), value.strip(), domain=".acmicpc.net")

    def _get(self, url: str, **kwargs) -> requests.Response:
        resp = self.session.get(url, **kwargs)
        resp.raise_for_status()
        if "login" in resp.url.lower():
            raise RuntimeError("Redirected to login — cookies may be expired or missing.")
        time.sleep(self.delay)
        return resp

    def _parse_status_page(self, html: str) -> tuple[list[dict], int | None]:
        """Return (submissions, next_min_id_or_None) from a status page."""
        soup = BeautifulSoup(html, "html.parser")
        table = soup.find("table", id="status-table")
        if not table:
            return [], None

        # Resolve column indices from the header row
        headers = [th.get_text(strip=True) for th in table.find("thead").find_all("th")]
        def col(name: str) -> int | None:
            try:
                return headers.index(name)
            except ValueError:
                return None

        lang_col_kr = col("언어")
        lang_col = lang_col_kr if lang_col_kr is not None else col("Language")

        submissions = []
        min_id: int | None = None

        for row in table.find("tbody").find_all("tr"):
            row_id = row.get("id", "")
            if not row_id.startswith("solution-"):
                continue
            submission_id = int(row_id.split("-", 1)[1])

            prob_link = row.find("a", href=re.compile(r"^/problem/\d+$"))
            if not prob_link:
                continue
            problem_id = prob_link.get_text(strip=True)

            cells = row.find_all("td")
            language = cells[lang_col].get_text(strip=True) if lang_col is not None and lang_col < len(cells) else "unknown"

            if min_id is None or submission_id < min_id:
                min_id = submission_id

            submissions.append({
                "submission_id": submission_id,
                "problem_id": problem_id,
                "language": language,
            })

        return submissions, min_id

    def fetch_all_accepted(self) -> list[dict]:
        params: dict = {
            "user_id": self.username,
            "result_id": 4,  # 맞았습니다
            "from_mine": 1,
        }

        all_submissions: list[dict] = []
        seen_ids: set[int] = set()
        page = 1

        while True:
            print(f"  Fetching page {page}...", end="\r", flush=True)
            resp = self._get(f"{BASE_URL}/status", params=params)
            page_subs, min_id = self._parse_status_page(resp.text)

            new_subs = [s for s in page_subs if s["submission_id"] not in seen_ids]
            if not new_subs:
                break

            for s in new_subs:
                seen_ids.add(s["submission_id"])
            all_submissions.extend(new_subs)

            if min_id is None:
                break

            params["top"] = min_id - 1
            page += 1

        print(f"  Fetched {len(all_submissions)} accepted submissions.    ")
        return all_submissions

    def fetch_source(self, submission_id: int) -> str | None:
        # Preferred: raw download endpoint returns plain source text
        try:
            resp = self._get(f"{BASE_URL}/source/download/{submission_id}")
            ctype = resp.headers.get("Content-Type", "")
            if "html" not in ctype.lower() and resp.text:
                return resp.text
        except requests.HTTPError:
            pass

        # Fallback: parse the source view page
        resp = self._get(f"{BASE_URL}/source/{submission_id}")
        soup = BeautifulSoup(resp.text, "html.parser")

        textarea = soup.find("textarea", attrs={"name": "source"}) or soup.find("textarea", id="code")
        if textarea:
            return textarea.get_text()

        code_div = soup.find("div", class_="CodeMirror-code")
        if code_div:
            return "\n".join(pre.get_text() for pre in code_div.find_all("pre"))

        return None

    def run(self):
        print(f"Fetching accepted submissions for '{self.username}'...")
        all_subs = self.fetch_all_accepted()

        # Group by problem, preserving newest-first order within each group
        by_problem: dict[str, list[dict]] = {}
        for sub in all_subs:
            by_problem.setdefault(sub["problem_id"], []).append(sub)

        print(f"Unique problems solved: {len(by_problem)}, total accepted submissions: {len(all_subs)}\n")

        downloaded = skipped = duplicate = failed = 0
        i = 0

        for pid, subs in by_problem.items():
            out_dir = self.output_dir / pid

            # Hash any pre-existing files so re-runs and cross-language duplicates are deduped
            seen_hashes: set[str] = set()
            if out_dir.exists():
                for f in out_dir.iterdir():
                    if f.is_file():
                        try:
                            seen_hashes.add(hashlib.sha256(f.read_bytes()).hexdigest())
                        except OSError:
                            pass

            for idx, sub in enumerate(subs):
                i += 1
                lang = sub["language"]
                normalized_lang = lang.split("/")[0].strip()
                ext = LANG_EXT.get(lang) or LANG_EXT.get(normalized_lang, ".txt")
                if ext == ".txt" and lang != "unknown":
                    print(f"  [WARN] unknown language '{lang}' for problem {pid}, saving as .txt")

                # Latest accepted gets the bare name; older unique implementations are tagged by submission id
                if idx == 0:
                    out_file = out_dir / f"{pid}{ext}"
                else:
                    out_file = out_dir / f"{pid}_{sub['submission_id']}{ext}"

                if out_file.exists():
                    skipped += 1
                    continue

                print(f"[{i}/{len(all_subs)}] {pid} ({lang}) -> {out_file}")
                code = self.fetch_source(sub["submission_id"])

                if code is None:
                    print(f"  -> FAILED to extract source (submission {sub['submission_id']})")
                    failed += 1
                    continue

                code_hash = hashlib.sha256(code.encode("utf-8", errors="replace")).hexdigest()
                if code_hash in seen_hashes:
                    print(f"  -> duplicate of an existing solution for {pid}, skipping")
                    duplicate += 1
                    continue

                seen_hashes.add(code_hash)
                out_dir.mkdir(parents=True, exist_ok=True)
                out_file.write_text(code, encoding="utf-8")
                downloaded += 1

        print(f"\nDone: {downloaded} downloaded, {skipped} skipped, {duplicate} duplicate, {failed} failed")
