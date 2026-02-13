# Hashline Proof of Concept

This project implements the "Hashline" harness strategy described in "The Harness Problem", which uses stable line content hashes as anchors for code edits.

## Files

-   `hashline.py`: The core implementation and a built-in demo.
-   `test_hashline.py`: Standard `unittest` suite verifying correctness and stability.
-   `hashline_cli.py`: Command-line interface wrapper.
-   `hashline-implementation-guide.md`: Detailed guide on implementing this strategy in an IDE.
-   `the-harness-problem.md`: Original article describing the concept.

## Usage

### Run the Demo
Demonstrates the core concept, including handling simulated file shifts.
```bash
python3 hashline.py
```

### Run the Tests
Verifies hash consistency, read formatting, and edit stability.
```bash
python3 test_hashline.py
```

### Manual Verification (CLI)
To test the CLI integration yourself:

1.  **Read a file** to get the current hash anchors:
    ```bash
    python3 hashline_cli.py read hashline.py
    ```
    *Output Example:* `4:2a65|def compute_hash(line_content):`

2.  **Edit the file** using the anchors from step 1:
    ```bash
    # Syntax: python3 hashline_cli.py edit <file> <start_anchor> <end_anchor> <new_content>
    python3 hashline_cli.py edit hashline.py "4:2a65" "4:2a65" "def compute_hash_v2(line_content):"
    ```

3.  **Verify the change**:
    ```bash
    grep "def compute_hash" hashline.py
    ```
