"""Small command-line companion for inspecting the same HTTP calls Muse makes."""
import argparse
import csv
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
import time
from urllib.error import HTTPError
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

HOST = "https://api.scrapeless.com"
SUBMIT = "/api/v1/scraper/request"
RESULT = "/api/v1/scraper/result/"
PAGE = "/api/v2/unlocker/request"


class NoRedirect(HTTPRedirectHandler):
    """Do not forward the API credential if the API host redirects."""
    def redirect_request(self, *args):
        return None


def call(path, key, payload=None):
    request = Request(HOST + path,
                      data=None if payload is None else json.dumps(payload).encode(),
                      headers={"x-api-token": key, "Content-Type": "application/json"})
    try:
        response = build_opener(NoRedirect()).open(request, timeout=90)
    except HTTPError as error:
        response = error
    with response:
        return response.status, response.read()


def organic(body):
    data = json.loads(body)
    entries = data.get("organic_results") if isinstance(data, dict) else None
    if not isinstance(entries, list):
        raise ValueError("Missing organic_results array. Inspect the saved response.")
    return [e for e in entries if isinstance(e, dict) and isinstance(e.get("link"), str)
            and urlsplit(e["link"]).scheme in ("http", "https")]


def safe_cell(value):
    # Text read from a remote search result must stay text in spreadsheets.
    text = str(value or "")
    return "'" + text if text.lstrip().startswith(("=", "+", "-", "@")) else text


def write_candidates(body, out):
    entries = organic(body)
    with (out / "candidates.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["title", "source_url"])
        writer.writerows((safe_cell(e.get("title")), safe_cell(e["link"])) for e in entries)
    print(f"{len(entries)} candidate links in {out / 'candidates.csv'}")


def search(out, key, *, query=None, task=None, send=call, pause=time.sleep):
    if query is not None:
        status, body = send(SUBMIT, key, {"actor": "scraper.google.search",
                            "input": {"q": query, "gl": "us", "hl": "en"}})
        (out / "submit.body").write_bytes(body)
        if status == 200:
            write_candidates(body, out)
            return
        if status != 201:
            raise ValueError(f"Search returned HTTP {status}. See submit.body.")
        task = json.loads(body).get("taskId")
    if not isinstance(task, str) or not task.strip():
        raise ValueError("No taskId was returned. Inspect the saved response.")
    (out / "task-id.txt").write_text(task, encoding="utf-8")
    for attempt in range(10):
        if attempt or query is not None:
            pause(3)
        status, body = send(RESULT + quote(task, safe=""), key)
        (out / f"poll-{attempt + 1}.body").write_bytes(body)
        if status == 200:
            write_candidates(body, out)
            return
        if status != 201:
            raise ValueError(f"Result query returned HTTP {status}. Task ID is saved.")
    raise ValueError("Task is still pending. Use resume with the saved ID and a fresh output directory.")


def page(out, key, url, send=call):
    if urlsplit(url).scheme not in ("https", "http") or not urlsplit(url).hostname:
        raise ValueError("Supply an absolute public product URL.")
    receipt = {"source_url": url, "checked_at_utc": datetime.now(timezone.utc).isoformat()}
    try:
        status, body = send(PAGE, key, {"actor": "unlocker.webunlocker",
                            "input": {"url": url, "method": "GET", "redirect": True},
                            "proxy": {"country": "US"}})
    except OSError as error:
        receipt.update(http_status=None, bytes=None, error=type(error).__name__)
        (out / "receipt.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
        raise
    (out / "page.body").write_bytes(body)
    receipt.update(http_status=status, bytes=len(body))
    (out / "receipt.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    if status != 200 or not body.strip():
        raise ValueError(f"HTTP {status}, {len(body)} bytes. No usable page confirmed.")
    print(f"HTTP {status}, {len(body)} bytes. Inspect page.body for variant, price and stock.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="cmd", required=True)
    for cmd, arg in [("search", "query"), ("resume", "task_id"), ("page", "url"), ("replay", "file")]:
        sub = commands.add_parser(cmd)
        sub.add_argument(arg)
        sub.add_argument("--out", required=True, type=Path, help="New output directory")
    args = parser.parse_args()
    key = os.environ.get("SCRAPELESS_API_KEY")
    if args.cmd != "replay" and not key:
        parser.error("Set SCRAPELESS_API_KEY before running a live command.")
    args.out.mkdir(mode=0o700, parents=True, exist_ok=False)
    if args.cmd == "replay":
        write_candidates(Path(args.file).read_bytes(), args.out)
    elif args.cmd == "page":
        page(args.out, key, args.url)
    elif args.cmd == "search":
        search(args.out, key, query=args.query)
    else:
        search(args.out, key, task=args.task_id)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(str(error))
