"""Unit tests for build_html and load_template."""

import json
import sys
from pathlib import Path

# Add the project root to the path so we can import viewer
sys.path.insert(0, str(Path(__file__).parent.parent))

import viewer


class TestLoadTemplate:
    def test_returns_string(self):
        template = viewer.load_template()
        assert isinstance(template, str)

    def test_contains_placeholder(self):
        template = viewer.load_template()
        assert "{{ MARKDOWN_CONTENT }}" in template
        assert "{{ TITLE }}" in template

    def test_caches_result(self):
        """Calling load_template twice returns the same object."""
        first = viewer.load_template()
        second = viewer.load_template()
        assert first is second


class TestBuildHtml:
    def test_injects_markdown_content(self):
        html = viewer.build_html("# Hello", "test.md")
        # The markdown should be JSON-encoded in the output
        assert json.dumps("# Hello") in html

    def test_injects_title(self):
        html = viewer.build_html("# Hello", "my-notes.md")
        assert "my-notes.md" in html

    def test_special_characters_are_escaped(self):
        """Markdown with quotes, backslashes, etc. should be safely encoded."""
        dangerous = 'He said "hello" & <script>alert("xss")</script>'
        html = viewer.build_html(dangerous, "test.md")
        # The raw dangerous string should NOT appear unescaped
        assert '<script>alert("xss")</script>' not in html
        # But the JSON-encoded version should be present
        assert json.dumps(dangerous) in html

    def test_multiline_markdown(self):
        md = "# Title\n\nParagraph one.\n\n## Subtitle\n\n- item"
        html = viewer.build_html(md, "doc.md")
        assert json.dumps(md) in html

    def test_empty_markdown(self):
        html = viewer.build_html("", "empty.md")
        assert '""' in html
        assert "empty.md" in html

    def test_unicode_content(self):
        md = "# 日本語テスト\n\nこんにちは世界"
        html = viewer.build_html(md, "unicode.md")
        assert json.dumps(md) in html

    def test_no_leftover_placeholders(self):
        html = viewer.build_html("# Test", "test.md")
        assert "{{ MARKDOWN_CONTENT }}" not in html
        assert "{{ TITLE }}" not in html
