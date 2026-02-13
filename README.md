# Hashline — Stable Code Editing via Content Hashes

A proof-of-concept implementation of the **Hashline** harness strategy, which uses deterministic line content hashes as stable anchors for code edits. This approach dramatically improves edit reliability across LLMs by eliminating dependence on fragile line numbers or exact text matching.

> Based on the article *["I Improved 15 LLMs at Coding in One Afternoon. Only the Harness Changed."](https://blog.can.ac/2026/02/12/the-harness-problem/)* by [Can Balioglu](https://blog.can.ac).

## How It Works

When the agent reads a file, every line is tagged with a 4-character content hash:

```
12:a3f1| function calculateTotal(items) {
13:b7c2|   return items.reduce((acc, item) => acc + item.price, 0);
14:9c8a| }
```

When editing, the agent references these tags instead of reproducing code. If the file shifts (lines inserted/deleted), the harness uses **proximity search** to find the correct anchor.

## Project Structure

```
.
├── test_hashline.py                          # Unit tests
├── README.md
├── .gitignore
└── .agent/skills/hashline_editing/           # Self-contained skill
    ├── SKILL.md                              # Agent instructions
    └── scripts/
        ├── hashline.py                       # Core library
        └── hashline_cli.py                   # CLI entry point
```

## Quick Start

### Run the Tests
```bash
python3 test_hashline.py -v
```

### Read a File with Hashes
```bash
python3 .agent/skills/hashline_editing/scripts/hashline_cli.py read <file>
```

### Edit a File Using Hash Anchors
```bash
# Replace a single line
python3 .agent/skills/hashline_editing/scripts/hashline_cli.py edit <file> "13:b7c2" "13:b7c2" "  return 0;"

# Replace a range of lines
python3 .agent/skills/hashline_editing/scripts/hashline_cli.py edit <file> "13:b7c2" "14:9c8a" "  return 0;\n}"

# Multi-line content via stdin
cat <<EOF | python3 .agent/skills/hashline_editing/scripts/hashline_cli.py edit <file> "13:b7c2" "14:9c8a" -
  // New implementation
  return 0;
}
EOF
```

## Setting Up the Skill in Another Project

The `.agent/skills/hashline_editing/` folder is fully self-contained. To use it in any project:

```bash
# Copy the skill folder into your project
mkdir -p /path/to/your/project/.agent/skills
cp -r .agent/skills/hashline_editing /path/to/your/project/.agent/skills/

# Or symlink to share a single source of truth
ln -s "$(pwd)/.agent/skills/hashline_editing" /path/to/your/project/.agent/skills/hashline_editing
```

Once the skill is in a project's `.agent/skills/` directory, the agent will automatically discover it and follow the instructions in `SKILL.md` when it encounters complex edits or edit failures.

## Key Design Decisions

| Decision | Rationale |
|---|---|
| **4-char MD5 hash** | 65k combinations — low collision risk while staying compact |
| **Trimmed input for hashing** | Whitespace-insensitive anchors; indentation changes don't break edits |
| **Empty line → `    `** | Reserved token avoids ambiguity with real content |
| **Proximity search** | If lines shift, the closest match to the expected position wins |
