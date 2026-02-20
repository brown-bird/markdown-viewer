#!/usr/bin/env python3
"""
Markdown Viewer — View markdown files in your browser.

Usage:
    python viewer.py <file.md>
    python viewer.py <file.md> --port 8080
"""

import argparse
import json
import sys
import webbrowser
from functools import partial
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import unquote


TEMPLATE = None


def load_template() -> str:
    """Read and cache the HTML template."""
    global TEMPLATE
    if TEMPLATE is None:
        template_path = Path(__file__).parent / "template.html"
        TEMPLATE = template_path.read_text(encoding="utf-8")
    return TEMPLATE


def build_html(markdown_text: str, title: str) -> str:
    """Inject markdown content into the HTML template."""
    template = load_template()
    encoded = json.dumps(markdown_text)
    html = template.replace("{{ MARKDOWN_CONTENT }}", encoded)
    html = html.replace("{{ TITLE }}", title)
    return html


class ViewerHandler(BaseHTTPRequestHandler):
    """Serves rendered markdown pages, resolving relative .md links."""

    def __init__(self, base_dir: Path, *args, **kwargs):
        self.base_dir = base_dir
        super().__init__(*args, **kwargs)

    def do_GET(self):
        # Decode the URL path and strip leading slash
        request_path = unquote(self.path.lstrip("/"))

        # Root request serves the original file
        if not request_path:
            request_path = self.server.root_file

        # Resolve the requested file relative to the base directory
        file_path = (self.base_dir / request_path).resolve()

        # Security: ensure the resolved path is within the base directory
        if not str(file_path).startswith(str(self.base_dir)):
            self.send_error(403, "Forbidden")
            return

        if not file_path.is_file():
            self.send_error(404, f"File not found: {request_path}")
            return

        # Only serve .md files
        if file_path.suffix.lower() not in (".md", ".markdown"):
            self.send_error(403, "Only markdown files can be viewed")
            return

        try:
            markdown_text = file_path.read_text(encoding="utf-8")
        except Exception as e:
            self.send_error(500, f"Error reading file: {e}")
            return

        html = build_html(markdown_text, file_path.name)
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))

    def log_message(self, format, *args):
        pass


def main():
    parser = argparse.ArgumentParser(description="View a markdown file in your browser.")
    parser.add_argument("file", help="Path to the markdown file to view")
    parser.add_argument("--port", type=int, default=8891, help="Port to serve on (default: 8891)")
    parser.add_argument("--no-open", action="store_true", help="Don't auto-open the browser")
    args = parser.parse_args()

    md_path = Path(args.file).resolve()
    if not md_path.is_file():
        print(f"Error: File not found: {md_path}", file=sys.stderr)
        sys.exit(1)

    base_dir = md_path.parent

    handler = partial(ViewerHandler, base_dir)
    server = HTTPServer(("127.0.0.1", args.port), handler)
    server.root_file = md_path.name

    url = f"http://127.0.0.1:{args.port}"
    print(f"Serving {md_path.name} at {url}")
    print(f"Base directory: {base_dir}")
    print("Press Ctrl+C to stop.")

    if not args.no_open:
        webbrowser.open(url)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
        server.server_close()


if __name__ == "__main__":
    main()
