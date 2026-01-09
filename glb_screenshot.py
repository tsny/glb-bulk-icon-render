#!/usr/bin/env python3
"""
CLI tool to recursively find GLB files in a folder and generate screenshots using screenshot-glb.
"""

import argparse
import sys
import os
import subprocess
from pathlib import Path


def find_glb_files(directory):
    """
    Recursively find all GLB files in a directory.
    
    Args:
        directory: Path to the directory to search
        
    Returns:
        List of Path objects for all GLB files found
    """
    directory = Path(directory)
    if not directory.exists():
        print(f"Error: Directory not found: {directory}")
        sys.exit(1)
    
    if not directory.is_dir():
        print(f"Error: Not a directory: {directory}")
        sys.exit(1)
    
    glb_files = list(directory.rglob("*.glb"))
    return sorted(glb_files)


def process_glb_file(glb_path, output_dir, counter=None):
    """
    Process a single GLB file using screenshot-glb.
    
    Args:
        glb_path: Path to the GLB file
        output_dir: Directory to save the output PNG file
        counter: Optional counter number for output filename
    """
    glb_path = Path(glb_path)
    output_dir = Path(output_dir)
    
    # Ensure output directory exists
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate output filename
    # If counter is provided, use it; otherwise just use the base filename
    if counter is not None:
        output_filename = f"{glb_path.stem}-{counter}.png"
    else:
        output_filename = f"{glb_path.stem}.png"
    
    output_path = output_dir / output_filename
    
    # Build the screenshot-glb command
    cmd = [
        "screenshot-glb",
        "-i", str(glb_path),
        "-o", str(output_path),
        "-w", "256",
        "-h", "256",
        "-m", "camera-orbit=55deg"
    ]
    
    # Run the command
    try:
        result = subprocess.run(
            cmd,
            check=True,
            capture_output=True,
            text=True
        )
        print(f"✓ Processed: {glb_path} -> {output_path}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Error processing {glb_path}:")
        print(f"  Command: {' '.join(cmd)}")
        print(f"  Error: {e.stderr}")
        return False
    except FileNotFoundError:
        print(f"Error: 'screenshot-glb' command not found.")
        print("Please make sure screenshot-glb is installed and in your PATH.")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Process GLB files and generate screenshots using screenshot-glb. "
                    "Accepts either a single GLB file or a folder (searches recursively).",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "input_path",
        type=str,
        help="Path to a GLB file or folder containing GLB files (searches recursively if folder)"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Show verbose output"
    )
    
    args = parser.parse_args()
    
    input_path = Path(args.input_path).resolve()
    
    # Check if input exists
    if not input_path.exists():
        print(f"Error: Path not found: {input_path}")
        sys.exit(1)
    
    # Determine if input is a file or folder
    if input_path.is_file():
        # Single file mode
        if input_path.suffix.lower() != '.glb':
            print(f"Error: File is not a GLB file: {input_path}")
            sys.exit(1)
        
        glb_files = [input_path]
        # Output directory is the parent directory of the file
        output_dir = input_path.parent / "GENERATED"
        
        if args.verbose:
            print(f"Processing single file: {input_path}")
            print(f"Output directory: {output_dir}")
        
    elif input_path.is_dir():
        # Folder mode - recursive search
        output_dir = input_path / "GENERATED"
        
        if args.verbose:
            print(f"Searching for GLB files in: {input_path}")
            print(f"Output directory: {output_dir}")
        
        glb_files = find_glb_files(input_path)
        
        if not glb_files:
            print(f"No GLB files found in: {input_path}")
            sys.exit(0)
    else:
        print(f"Error: Path is neither a file nor a directory: {input_path}")
        sys.exit(1)
    
    print(f"Found {len(glb_files)} GLB file(s)")
    print(f"Output will be saved to: {output_dir}")
    print()
    
    # Process each GLB file
    success_count = 0
    fail_count = 0
    
    for i, glb_file in enumerate(glb_files, 1):
        if args.verbose:
            print(f"[{i}/{len(glb_files)}] Processing: {glb_file}")
        
        if process_glb_file(glb_file, output_dir, counter=i):
            success_count += 1
        else:
            fail_count += 1
    
    # Summary
    print()
    print("=" * 60)
    print(f"Summary: {success_count} succeeded, {fail_count} failed")
    print("=" * 60)


if __name__ == "__main__":
    main()
