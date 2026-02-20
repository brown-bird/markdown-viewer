"""Integration tests for the markdown viewer server."""

import json
import sys
import threading
from functools import partial
from http.server import HTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

import viewer

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture()
def server():
    """Start a viewer server on a random port, yield the base URL, then shut down."""
    base_dir = FIXTURES.resolve()
    handler = partial(viewer.ViewerHandler, base_dir)
    httpd = HTTPServer(("127.0.0.1", 0), handler)
    httpd.root_file = "simple.md"
    port = httpd.server_address[1]

    thread = threading.Thread(target=httpd.serve_forever)
    thread.daemon = True
    thread.start()

    yield f"http://127.0.0.1:{port}"

    httpd.shutdown()
    httpd.server_close()


def get(url):
    """Fetch a URL and return (status_code, body)."""
    response = urlopen(url)
    return response.status, response.read().decode("utf-8")


def get_status(url):
    """Fetch a URL and return just the status code (handles errors)."""
    try:
        response = urlopen(url)
        return response.status
    except HTTPError as e:
        return e.code


# --- Root path ---


class TestRootPath:
    def test_root_returns_200(self, server):
        status, _ = get(server + "/")
        assert status == 200

    def test_root_serves_root_file(self, server):
        _, body = get(server + "/")
        # simple.md contains "# Hello World" — check for the escaped version
        assert "# Hello World" in body

    def test_root_has_correct_title(self, server):
        _, body = get(server + "/")
        assert "<title>simple.md</title>" in body

    def test_root_content_type_is_html(self, server):
        response = urlopen(server + "/")
        content_type = response.headers.get("Content-Type")
        assert "text/html" in content_type


# --- Relative links ---


class TestRelativeLinks:
    def test_subdirectory_file_returns_200(self, server):
        status, _ = get(server + "/subdir/linked.md")
        assert status == 200

    def test_subdirectory_file_has_correct_content(self, server):
        _, body = get(server + "/subdir/linked.md")
        assert "# Linked File" in body

    def test_subdirectory_file_has_correct_title(self, server):
        _, body = get(server + "/subdir/linked.md")
        assert "<title>linked.md</title>" in body


# --- Error handling ---


class TestErrors:
    def test_missing_file_returns_404(self, server):
        status = get_status(server + "/nonexistent.md")
        assert status == 404

    def test_non_markdown_file_returns_403(self, server):
        status = get_status(server + "/not-markdown.txt")
        assert status == 403

    def test_path_traversal_is_blocked(self, server):
        status = get_status(server + "/../../etc/passwd")
        # Should be 403 or 404, never 200
        assert status in (403, 404)

    def test_encoded_path_traversal_is_blocked(self, server):
        status = get_status(server + "/%2e%2e/%2e%2e/etc/passwd")
        assert status in (403, 404)


# --- CLI ---


class TestCLI:
    def test_missing_file_exits_with_error(self, tmp_path):
        """main() should exit with code 1 if the file doesn't exist."""
        sys.argv = ["viewer.py", str(tmp_path / "nope.md")]
        with pytest.raises(SystemExit) as exc_info:
            viewer.main()
        assert exc_info.value.code == 1

    def test_missing_file_prints_error(self, tmp_path, capsys):
        """main() should print an error message for missing files."""
        missing = tmp_path / "nope.md"
        sys.argv = ["viewer.py", str(missing)]
        with pytest.raises(SystemExit):
            viewer.main()
        captured = capsys.readouterr()
        assert "File not found" in captured.err
