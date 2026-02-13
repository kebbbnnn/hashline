---
name: hashline-editing
description: Use the Hashline harness to read and edit files with high stability, especially useful for complex refactors or when line numbers are shifting.
---

# Hashline Editing

The Hashline harness provides a stable way to edit files using content hashes as anchors instead of fragile line numbers or full-text replacement.

## When to Use
- **Complex Edits**: When standard `replace_file_content` or `multi_replace` tools are failing due to whitespace or context mismatches.
- **Shifted Code**: When file content might have changed (lines inserted/deleted) since your last read.
- **High Reliability**: When you need to ensure precise targeting of code blocks.

## Workflow

### 1. Read with Hashes
Instead of `view_file`, use the CLI to get a "Hashlined" view.

```bash
python3 hashline_cli.py read <file_path>
```

**Output Format**:
```
12:a3f1| function foo() {
13:b7c2|   return true;
14:9c8a| }
```

### 2. Apply Edit
Use the `edit` command with the start and end anchors from the read output.

```bash
# General Syntax
python3 hashline_cli.py edit <file_path> <start_anchor> <end_anchor> <new_content>

# Example: Replacing lines 13-14
python3 hashline_cli.py edit src/main.py "13:b7c2" "14:9c8a" "  return false;\n}"
```

**Using Stdin for Multi-line Content**:
For large code blocks, pipe content into the command using `-` as the content argument.

```bash
cat <<EOF | python3 hashline_cli.py edit src/main.py "13:b7c2" "14:9c8a" -
  // New implementation
  return false;
}
EOF
```

## Troubleshooting
- **"Error locating start anchor"**: The code block you are targeting has changed too drastically or the hash is incorrect. Re-read the file with `hashline_cli.py read` to get fresh anchors.
- **"Resolved end line is before start line"**: You likely swapped the start and end anchors.
