import argparse
import sys
import os
from hashline import read_file_with_hashes, apply_hashline_edit

def cmd_read(args):
    """Handler for the 'read' command."""
    if not os.path.exists(args.file):
        print(f"Error: File '{args.file}' not found.", file=sys.stderr)
        sys.exit(1)
        
    with open(args.file, 'r', encoding='utf-8') as f:
        content = f.read()
        
    print(read_file_with_hashes(content))

def cmd_edit(args):
    """Handler for the 'edit' command."""
    if not os.path.exists(args.file):
        print(f"Error: File '{args.file}' not found.", file=sys.stderr)
        sys.exit(1)
        
    with open(args.file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # args.content might be passed as a string properly quoted by the shell
    # but strictly speaking, standard input is safer for multi-line content.
    # For this CLI we'll support both: explicit arg or stdin if arg is "-"
    
    replacement_content = args.content
    if replacement_content == "-":
        replacement_content = sys.stdin.read()
        
    success, result = apply_hashline_edit(content, args.start_anchor, args.end_anchor, replacement_content)
    
    if success:
        with open(args.file, 'w', encoding='utf-8') as f:
            f.write(result)
        print(f"Successfully edited '{args.file}'.")
    else:
        print(f"Edit Failed: {result}", file=sys.stderr)
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description="Hashline Harness CLI")
    subparsers = parser.add_subparsers(dest='command', required=True)
    
    # READ Command
    parser_read = subparsers.add_parser('read', help='Read a file with hash annotations')
    parser_read.add_argument('file', help='Path to the file to read')
    parser_read.set_defaults(func=cmd_read)
    
    # EDIT Command
    parser_edit = subparsers.add_parser('edit', help='Apply an edit using hash anchors')
    parser_edit.add_argument('file', help='Path to the file to edit')
    parser_edit.add_argument('start_anchor', help='Start anchor (e.g. 12:a3f1)')
    parser_edit.add_argument('end_anchor', help='End anchor (e.g. 15:e9c2)')
    parser_edit.add_argument('content', help='New content. Use "-" to read from stdin.')
    parser_edit.set_defaults(func=cmd_edit)
    
    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
