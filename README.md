# GLB Screenshot CLI

A simple CLI tool to process GLB files and generate PNG screenshots using `screenshot-glb`. Accepts either a single GLB file or a folder (searches recursively).

This tool, by default, renders little 256x256 icons of any .glb file in a dir.

## Requirements

- Python 3.7+
- `screenshot-glb` installed and available in your PATH

Install that with Shopify's tool: https://github.com/Shopify/screenshot-glb/issues/121

Make sure to follow the instructions in that thread, since the command might hang, at least on WSL linux

## Usage

```bash
python glb_screenshot.py <input_path> [options]
```

### Arguments

- `input_path`: Path to a GLB file or folder containing GLB files (searches recursively if folder)

### Options

- `-v, --verbose`: Show verbose output during processing

### Examples

```bash
# Process a single GLB file
python glb_screenshot.py model.glb

# Process all GLB files in a folder recursively
python glb_screenshot.py /path/to/models

# With verbose output
python glb_screenshot.py /path/to/models -v
```

## How it works

The script:
1. If given a file: processes that single GLB file
2. If given a folder: recursively searches for all `.glb` files
3. For each GLB file found, runs:
   ```bash
   screenshot-glb -i FILENAME.glb -o FILENAME-NUMBER.png -w 256 -h 256 -m "camera-orbit=55deg"
   ```
4. Saves all output PNG files in a `GENERATED` folder:
   - For a single file: `GENERATED` folder in the file's parent directory
   - For a folder: `GENERATED` folder in the root folder

## Output

- All screenshots are saved in a `GENERATED` folder
- Screenshots are saved as `FILENAME-NUMBER.png` where NUMBER is the order in which files were processed
- Each screenshot is 256x256 pixels
- Camera is set to orbit at 55 degrees
