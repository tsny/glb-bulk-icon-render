# GLB Screenshot CLI

A simple CLI tool to process GLB files and generate PNG screenshots using `screenshot-glb`. Accepts a GLB file, folder (searches recursively), or JSON file (reads source_file paths from objects).

This tool, by default, renders little 256x256 icons of any .glb file in a dir.

## Requirements

- Python 3.7+
- `screenshot-glb` installed and available in your PATH

Install screenshot-glb with Shopify's tool: https://github.com/Shopify/screenshot-glb/issues/121

Make sure to follow the instructions in that thread, since the command might hang, at least on WSL linux

## Usage

```bash
python glb_screenshot.py <input_path> [options]
```

### Arguments

- `input_path`: Path to a GLB file, folder containing GLB files (searches recursively), or JSON file

### Options

- `-v, --verbose`: Show verbose output during processing

### Examples

```bash
# Process a single GLB file
python glb_screenshot.py model.glb

# Process all GLB files in a folder recursively
python glb_screenshot.py /path/to/models

# Process JSON file - reads source_file paths from objects and processes GLB files
python glb_screenshot.py meshes.json

# With verbose output
python glb_screenshot.py /path/to/models -v
```

## How it works

The script:
1. **If given a GLB file**: processes that single GLB file
2. **If given a folder**: recursively searches for all `.glb` files
3. **If given a JSON file**:
   - Reads the JSON file as an array of objects
   - Extracts `source_file` field from each object
   - **Filters**: Only processes entries where `source_file` ends with `.glb`
   - **Path conversion**: If a path contains `C:/Users` or `C:\Users` and doesn't exist, automatically converts to WSL path format (`/mnt/c/Users/...`)
   - **Validation**: Only processes files that actually exist on the filesystem
   - Processes all valid GLB files found
4. For each GLB file found, runs:
   ```bash
   screenshot-glb -i FILENAME.glb -o FILENAME-NUMBER.png -w 256 -h 256 -m "camera-orbit=55deg"
   ```
5. Saves all output PNG files in a `GENERATED` folder:
   - For a single file: `GENERATED` folder in the file's parent directory
   - For a folder: `GENERATED` folder in the root folder
   - For a JSON file: `GENERATED` folder in the JSON file's parent directory

## JSON File Format

The JSON file should be an array of objects, where each object has a `source_file` field:

```json
[
  {
    "asset_name": "MyMesh",
    "source_file": "/path/to/mesh.glb"
  },
  {
    "asset_name": "AnotherMesh",
    "source_file": "C:/Users/username/models/another.glb"
  }
]
```

### JSON Processing Logic

1. **Filtering**: Only entries where `source_file` ends with `.glb` are considered
2. **Path handling**: 
   - Paths are used as-is from the JSON file
   - If a path contains `C:/Users` or `C:\Users` and the file doesn't exist, the tool automatically tries the WSL equivalent (`/mnt/c/Users/...`)
   - This is useful when running in WSL with JSON files exported from Windows/Unreal Engine
3. **Validation**: Only files that exist on the filesystem are processed
4. **Output**: Shows progress including:
   - Number of items found in JSON
   - Source paths being processed
   - Windows to WSL path conversions (when applicable)

## Output

- All screenshots are saved in a `GENERATED` folder
- Screenshots are saved as `FILENAME-NUMBER.png` where NUMBER is the order in which files were processed
- Each screenshot is 256x256 pixels
- Camera is set to orbit at 55 degrees
