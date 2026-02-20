# Markdown Viewer Demo

This is a sample markdown file to test the viewer.

## Text Formatting

Here is some **bold text**, some *italic text*, and some `inline code`. You can also do ~~strikethrough~~ and ***bold italic***.

## Links and Images

- [Visit GitHub](https://github.com)
- [OpenAI](https://openai.com)

## Lists

### Unordered List

- First item
- Second item
  - Nested item A
  - Nested item B
- Third item

### Ordered List

1. Step one
2. Step two
3. Step three

## Code Blocks

### Python

```python
def fibonacci(n):
    """Generate the first n Fibonacci numbers."""
    a, b = 0, 1
    result = []
    for _ in range(n):
        result.append(a)
        a, b = b, a + b
    return result

print(fibonacci(10))
```

### JavaScript

```javascript
const fetchData = async (url) => {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`);
  }
  return response.json();
};
```

### Bash

```bash
#!/bin/bash
for file in *.md; do
    echo "Processing: $file"
    wc -l "$file"
done
```

## Blockquotes

> This is a blockquote. It can span multiple lines
> and will be styled with a left border.
>
> — Someone wise

## Tables

| Language   | Typing     | Year |
|------------|------------|------|
| Python     | Dynamic    | 1991 |
| Rust       | Static     | 2010 |
| Go         | Static     | 2009 |
| JavaScript | Dynamic    | 1995 |
| TypeScript | Static     | 2012 |

## Horizontal Rule

---

## Task List

- [x] Create the HTML template
- [x] Create the Python server
- [ ] Add dark mode
- [ ] Add file watching

## Nested Blockquote

> Level 1
> > Level 2
> > > Level 3

That's it! If everything above renders nicely, the viewer is working.
