# Markdown Viewer

A lightweight, local markdown viewer that renders `.md` files in your browser with a clean, GitHub-inspired theme.

## Features

- Render any markdown file in the browser from the command line
- GitHub-flavored markdown support (tables, task lists, fenced code blocks)
- Syntax highlighting for common languages
- Relative `.md` links work — click through linked documents
- No dependencies beyond Python 3 (standard library only)

## Usage

```bash
python3 viewer.py <file.md>
```

This starts a local server and opens the rendered file in your browser. Press `Ctrl+C` to stop.

### Options

| Flag | Description |
|------|-------------|
| `--port PORT` | Use a custom port (default: 8891) |
| `--no-open` | Start the server without opening the browser |

### Global access

Add an alias to your `~/.zshrc` (or `~/.bashrc`):

```bash
alias mdview='python3 /path/to/markdown_viewer/viewer.py'
```

Then use it from anywhere:

```bash
mdview README.md
```

## Testing

Install pytest (one time):

```bash
pip3 install pytest
```

Run the test suite:

```bash
python3 -m pytest tests/ -v
```

Tests cover HTML generation (template injection, XSS escaping, unicode), server routing (relative links, error codes, path traversal blocking), and CLI validation.

## Files

| File | Purpose |
|------|---------|
| `viewer.py` | Python server and CLI entry point |
| `template.html` | HTML template with embedded CSS and JS |
| `sample.md` | Sample markdown file for testing |
