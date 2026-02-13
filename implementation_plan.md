# Hashline Test Implementation Plan

## Goal
Verify the correctness and stability of the Hashline harness implementation using a formal test suite.

## Proposed Changes

### 1. Refactor `hashline_demo.py`
-   **Action**: Wrap the existing demonstration code at the bottom of the file in a `if __name__ == "__main__":` block.
-   **Reason**: This allows `test_hashline.py` to import the functions (`compute_hash`, `read_file_with_hashes`, `apply_hashline_edit`) without executing the demo print statements.

### 2. Create `test_hashline.py`
-   **Framework**: Python `unittest`.
-   **Key Test Cases**:
    -   `test_hashing_consistency`: Ensure same input -> same 4-char hash. verify empty line hash.
    -   `test_read_format`: Verify output format `LINE:HASH| CONTENT`.
    -   `test_simple_edit`: Replace a line in a static file.
    -   `test_shifted_edit`: Insert a line at the top, then try to edit an old line using old anchors (verify proximity search).
    -   `test_ambiguous_hash`: Create a file with identical lines, try to edit one specific instance.
    -   `test_invalid_anchors`: Try to edit with non-existent hashes or swapped start/end.

## Integration Plan (New)
To make Hashline usable by the agent:
1.  **Create `hashline_cli.py`**: A robust CLI interface exposing `read` and `edit` commands.
2.  **Create Skill**: Add `.agent/skills/hashline_editing/SKILL.md` instructing the agent on when/how to use this CLI instead of standard tools.

## Verification
-   Run `python3 test_hashline.py` and ensure all tests pass.
-   Run `python3 hashline_cli.py read hashline_demo.py` to verify CLI.
