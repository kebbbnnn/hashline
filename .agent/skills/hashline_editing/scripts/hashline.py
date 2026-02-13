import hashlib
import re

def compute_hash(line_content):
    """
    Computes a deterministic 4-char hash for a line.
    Recommendation 1: Increased hash length to reduce collisions.
    Recommendation 2: Explicit handling for empty/whitespace-only lines.
    """
    stripped = line_content.strip()
    if not stripped:
        return "    " # 4 spaces as visual/reserved hash for empty lines
    
    # Use MD5, take first 4 chars
    m = hashlib.md5(stripped.encode('utf-8'))
    return m.hexdigest()[:4]

def read_file_with_hashes(file_content):
    """
    Simulates the 'read' tool.
    Returns content formatted as: LINE_NUM:HASH| CONTENT
    """
    lines = file_content.splitlines()
    output = []
    
    for i, line in enumerate(lines):
        line_num = i + 1
        h = compute_hash(line)
        # Format: 1:a3f1| content
        formatted_line = f"{line_num}:{h}|{line}"
        output.append(formatted_line)
        
    return "\n".join(output)

def parse_anchor(anchor_str):
    """Parses 'LINE:HASH' into (line_int, hash_str)."""
    try:
        if ':' not in anchor_str:
            # Maybe just a hash? Assume line 0 if not provided, but better to require format
            return None, anchor_str
        parts = anchor_str.split(':')
        return int(parts[0]), parts[1]
    except ValueError:
        return None, anchor_str

def find_best_match(lines, target_line_num, target_hash):
    """
    Recommendation 3: Context/Region Checking.
    Finds the line index that matches the hash, prioritizing the one closest 
    to the target_line_num (handling shifted code).
    """
    matches = []
    for i, line in enumerate(lines):
        if compute_hash(line) == target_hash:
            matches.append(i)
            
    if not matches:
        return None, "Hash not found"
    
    if len(matches) == 1:
        return matches[0], "Unique match"
    
    # Multiple matches: find closest to the hint line number
    # target_line_num is 1-based, matches are 0-based
    if target_line_num is None:
         # Fallback: if no line number provided, just pick the first? Or fail?
         # Let's pick the first for now.
         return matches[0], "Multiple matches, no line hint, picked first."

    target_idx = target_line_num - 1
    best_idx = min(matches, key=lambda i: abs(i - target_idx))
    
    # Optional: logic to reject if too far? 
    # For now, we trust the closest match.
    return best_idx, "Resolved ambiguous match by proximity"

def apply_hashline_edit(original_content, start_anchor, end_anchor, new_content):
    """
    Simulates the 'edit' tool with stability improvements.
    """
    lines = original_content.splitlines()
    
    # Parse anchors
    start_line_hint, start_hash = parse_anchor(start_anchor)
    end_line_hint, end_hash = parse_anchor(end_anchor)
    
    # 1. Locate Start
    start_idx, msg = find_best_match(lines, start_line_hint, start_hash)
    if start_idx is None:
        return False, f"Error locating start anchor '{start_anchor}': {msg}"
        
    # 2. Locate End
    end_idx, msg_end = find_best_match(lines, end_line_hint, end_hash)
    if end_idx is None:
        return False, f"Error locating end anchor '{end_anchor}': {msg_end}"
    
    # Context Check: Ensure indices make sense
    if end_idx < start_idx:
        return False, f"Error: Resolved end line ({end_idx+1}) is before start line ({start_idx+1})."
        
    # Apply Edit
    new_lines = new_content.splitlines()
    updated_lines = lines[:start_idx] + new_lines + lines[end_idx+1:]
    return True, "\n".join(updated_lines)

# --- DEMONSTRATION ---

if __name__ == "__main__":
    # 1. The "File" State
    mock_file = """function hello() {
      // meaningful comment
      console.log("Hello World");
      
      return true;
    }"""

    print("=== 1. Agent Reads File ===")
    hashed_view = read_file_with_hashes(mock_file)
    print(hashed_view)

    # 2. Simulation: Code Shifts!
    # Someone inserts a line at the top, shifting everything down by 1.
    # The agent doesn't know this yet. It plans to edit using old line numbers.
    print("\n=== 2. Simulation: File changes externally (lines shift) ===")
    shifted_file = "// Header\n" + mock_file
    print("(File now has an extra line at the top)")

    # 3. Agent Requests Edit using OLD line numbers
    # Old view:
    # 3:....|   console.log("Hello World");
    # Let's parse the original hashed view to get the anchor
    original_lines_view = hashed_view.splitlines()
    target_line_view = original_lines_view[2] # line 3 in original (index 2)
    print(f"Targeting logic from old read: {target_line_view}")

    # Extract anchor "3:HASH" (e.g. "3:e8f1")
    anchor_part = target_line_view.split('|')[0]
    start_anchor = anchor_part
    end_anchor = anchor_part

    print(f"Agent sends edit request: {start_anchor} -> '  console.log(\"Hello Stable\");'")

    # 4. Apply Edit to Shifted File
    new_code = '  console.log("Hello Stable");'
    success, result = apply_hashline_edit(shifted_file, start_anchor, end_anchor, new_code)

    if success:
        print("\n=== 3. Edit Applied Successfully (Despite Shift) ===")
        print(result)
    else:
        print(f"\n=== Edit Failed: {result} ===")

    # Verify Empty Line Handling
    print("\n=== 4. Check Hashing of Empty Lines ===")
    print(f"Empty line hash: '{compute_hash('')}'")
