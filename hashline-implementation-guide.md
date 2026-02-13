# Hashline Harness Implementation Guide

This guide outlines how to implement the "Hashline" strategy described in *The Harness Problem* within an IDE or agentic coding environment (like Antigravity).

## 1. The Core Concept

The goal is to replace flaky, token-heavy edit methods (like `apply_patch` or `str_replace`) with a deterministic, anchor-based approach.

**The "Harness" Middleware:**
You introduce a processing layer between the Agent (LLM) and the File System. The Agent never sees raw files; it sees "Hashlined" files.

## 2. Architecture

### A. The Read Interceptor (Agent Perception)
When the Agent requests to read a file (e.g., `view_file`), the Harness intercepts the output and augments it.

**Transformation:**
For every line `L` at index `i`:
1.  Compute `H = hash(L)`.
2.  Format line as: `<line_num>:<H>| <content>`

**Hashing Algorithm:**
-   **Input**: The line content (trimmed).
-   **Function**: MD5 (truncated).
-   **Output**: First 4 alphanumeric characters (e.g., `a3f1`).
-   **Empty Lines**: Represented by a fixed token (e.g., `    ` or `0000`) to avoid ambiguity.

**Result for Agent:**
```javascript
12:a3f1| function calculateTotal(items) {
13:b7c2|   return items.reduce((acc, item) => {
14:9c8a|     return acc + item.price;
15:f1d4|   }, 0);
16:22e9| }
```

### B. The Write Interceptor (Agent Action)
When the Agent wants to edit, it uses a new tool: `apply_hash_edit`.

**Tool Signature:**
```python
def apply_hash_edit(
    file_path: str,
    start_anchor: str,  # e.g., "13:b7c2"
    end_anchor: str,    # e.g., "15:f1d4"
    new_content: str
)
```

**Execution Logic:**
1.  **Read** the current file from disk and re-compute hashes.
2.  **Locate Anchors with Fuzzy Search**:
    *   Search for lines matching the hash.
    *   If multiple matches exist, pick the match closest to the provided line number hint.
    *   *This robustly handles cases where code has shifted up or down since the last read.*
3.  **Verify** integrity (ensure `end_line >= start_line`).
4.  **Replace** the identified range with `new_content`.

### C. Advantages
1.  **Robustness**: If whitespace changes elsewhere, the hashes for the target block remain valid. Moved code is correctly located via the unique hash.
2.  **Token Efficiency**: The model only quotes the short anchors (`13:b7c2`), not the content.
3.  **Precision**: Ambiguity is resolved by hash uniqueness + proximity to the hint.

## 3. Implementation Steps for Antigravity

### Python Prototype (`hashline.py`)
A proof-of-concept is available in this directory, implementing:
- **4-character MD5 hashes** for lower collision probability.
- **Special handling for empty lines** to avoid visual noise or ambiguity.
- **Proximity-based anchor resolution**: If a file changes (e.g., lines inserted at the top), the harness finds the correct anchor by searching near the expected location, rather than failing strictly on line numbers.

## 4. Stability & Edge Cases (Addressed)
-   **Hash Collisions**: Mitigated by using 4 chars (65k combinations) and proximity checks.
-   **Empty Lines**: Explicitly handled with a reserved hash.
-   **Stale Reads (Shifted Code)**: Resolved by the fuzzy search logic.
