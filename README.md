# Hashline Proof of Concept

This project implements the "Hashline" harness strategy described in "The Harness Problem", which uses stable line content hashes as anchors for code edits.

## Project Structure

```
.
├── test_hashline.py                          # Unit tests
├── the-harness-problem.md                    # Original article
├── hashline-implementation-guide.md          # Implementation guide
└── .agent/skills/hashline_editing/
    ├── SKILL.md                              # Skill definition (agent instructions)
    └── scripts/
        ├── hashline.py                       # Core library
        └── hashline_cli.py                   # CLI entry point
```

## Usage

### Run the Demo
```bash
python3 .agent/skills/hashline_editing/scripts/hashline.py
```

### Run the Tests
```bash
python3 test_hashline.py -v
```

### CLI: Read a File with Hashes
```bash
python3 .agent/skills/hashline_editing/scripts/hashline_cli.py read <file>
```

### CLI: Edit a File Using Hash Anchors
```bash
python3 .agent/skills/hashline_editing/scripts/hashline_cli.py edit <file> <start_anchor> <end_anchor> <new_content>
```

## Using in Other Projects

Copy or symlink the `.agent/skills/hashline_editing/` folder into any project:
```bash
# From another project root:
mkdir -p .agent/skills
cp -r /path/to/this/project/.agent/skills/hashline_editing .agent/skills/
```

The skill is fully self-contained — everything the agent needs is inside that folder.
