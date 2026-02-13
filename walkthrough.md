# Hashline Walkthrough

## Overview
We implemented and verified a "Hashline" harness as described in *The Harness Problem*. This harness uses stable line content hashes as anchors for editing, significantly improving robustness against whitespace changes and code shifts compared to traditional line-number or search-replace methods.

## Components Created

### 1. Prototype (`hashline.py`)
A Python module implementing the core logic:
-   **`compute_hash(line)`**: Generates a 4-char MD5 hash. Handles empty lines with a reserved `    ` token.
-   **`read_file_with_hashes(content)`**: Formats file content as `LINE_NUM:HASH| CONTENT`.
-   **`apply_hashline_edit()`**: Applies edits using `start_anchor` and `end_anchor`.
    -   *Key Feature*: Uses **Proximity Search**. If the file changes (e.g., lines inserted at the top), it finds the anchor nearest to the expected line number rather than failing.

### 2. Test Suite (`test_hashline.py`)
A `unittest` suite covering:
1.  **Consistency**: Hashing is deterministic.
2.  **Read Format**: Output matches the expected format for the Agent.
3.  **Simple Edit**: Replacing lines in a static file.
4.  **Shifted Edit (Stability)**: Successfully getting the correct line even after a new line is inserted at the top of the file.
5.  **Ambiguous Resolution**: Correctly identifying which of two identical lines to edit based on context/position.
6.  **Error Handling**: Rejecting invalid hashes or swapped anchors.

### 3. CLI Tool (`hashline_cli.py`)
A command-line interface for the harness.

**Usage**:
```bash
# Read a file with hashes
python3 hashline_cli.py read <file>

# Edit a file
python3 hashline_cli.py edit <file> <start_anchor> <end_anchor> <new_content>
```

### 4. Agent Skill (`.agent/skills/hashline_editing/SKILL.md`)
A skill definition instructing the agent on when and how to use the CLI for stable editing.

## Verification Results
-   **Unit Tests**: `Ran 7 tests in 0.001s OK`
-   **CLI Verification**: Validated `read` command output format.

The system is now fully integrated and ready for use in agentic workflows.
