"""
Unreal Engine Python script to query static meshes and their source file paths.

This script can be run in Unreal Editor's Python console or via command line.
To use manually in Unreal Editor:
1. Open the project in Unreal Editor
2. Go to Window > Developer Tools > Output Log
3. Switch to Python tab
4. Copy and paste this script (set OUTPUT_FILE path first)
5. Run the script

The script will output a JSON file with all static meshes and their source file paths.
"""

import unreal
import json
import os

# ============================================================================
# CONFIGURATION: Set the output file path here
# ============================================================================
# For manual use in Unreal Editor, set this to your desired output path:
OUTPUT_FILE = r"C:\\Users\\tsny7\\Desktop\\output.json"  # Change this path!

# ============================================================================
# Script starts here
# ============================================================================

# Get the Asset Registry
asset_registry = unreal.AssetRegistryHelpers.get_asset_registry()

# Define a filter to search for Static Mesh assets
# Only search in user's Content folder (/Game/), exclude engine content
filter = unreal.ARFilter(
    class_names=["StaticMesh"],
    package_paths=["/Game"],  # Only search in user's Content folder
    recursive_paths=True
)

# Retrieve assets that match the filter
assets = asset_registry.get_assets(filter)

# Collect static mesh data
static_meshes = []
errors = []

for asset in assets:
    try:
        # Collect all available data from asset registry
        mesh_data = {
            'asset_name': str(asset.asset_name) if hasattr(asset, 'asset_name') else None,
            'object_path': str(asset.object_path) if hasattr(asset, 'object_path') else None,
            'package_name': str(asset.package_name) if hasattr(asset, 'package_name') else None,
            'package_path': str(asset.package_path) if hasattr(asset, 'package_path') else None,
            'class_name': str(asset.asset_class_path.asset_name) if hasattr(asset, 'asset_class_path') and asset.asset_class_path else None,
            'class_path': str(asset.asset_class_path) if hasattr(asset, 'asset_class_path') else None,
        }
        
        # Try to get source file paths from import data
        source_files = []
        import_data_info = {}
        
        # Try to load the asset and get import data
        try:
            asset_obj = asset.get_asset()
            if asset_obj:
                # Try multiple methods to get import data
                import_data = None
                
                # Method 1: get_editor_property
                try:
                    import_data = asset_obj.get_editor_property('asset_import_data')
                except:
                    pass
                
                # Method 2: Direct attribute access
                if not import_data and hasattr(asset_obj, 'asset_import_data'):
                    try:
                        import_data = asset_obj.asset_import_data
                    except:
                        pass
                
                # If we got import data, extract all source files
                if import_data:
                    try:
                        # Try to get all source files
                        if hasattr(import_data, 'extract_filenames'):
                            filenames = import_data.extract_filenames()
                            if filenames:
                                source_files = [str(f) for f in filenames]
                        elif hasattr(import_data, 'get_first_filename'):
                            first_file = import_data.get_first_filename()
                            if first_file:
                                source_files = [str(first_file)]
                        elif hasattr(import_data, 'extract_filename'):
                            # Try to get multiple files by index
                            for i in range(10):  # Try up to 10 files
                                try:
                                    filename = import_data.extract_filename(i)
                                    if filename:
                                        source_files.append(str(filename))
                                    else:
                                        break
                                except:
                                    break
                    except Exception as e:
                        pass
                    
                    # Try to get additional import data properties
                    try:
                        if hasattr(import_data, 'get_source_data'):
                            import_data_info['source_data'] = str(import_data.get_source_data())
                    except:
                        pass
                    
                    try:
                        if hasattr(import_data, 'get_source_file_path'):
                            import_data_info['source_file_path'] = str(import_data.get_source_file_path())
                    except:
                        pass
                
                # Try to get additional asset properties
                try:
                    if hasattr(asset_obj, 'get_path_name'):
                        mesh_data['asset_path_name'] = str(asset_obj.get_path_name())
                except:
                    pass
                
                try:
                    if hasattr(asset_obj, 'get_full_name'):
                        mesh_data['asset_full_name'] = str(asset_obj.get_full_name())
                except:
                    pass
                
                # Try to get file path if available
                try:
                    if hasattr(asset_obj, 'get_path'):
                        mesh_data['asset_file_path'] = str(asset_obj.get_path())
                except:
                    pass
        except Exception as load_error:
            # Asset couldn't be loaded, but we still have registry data
            mesh_data['load_error'] = str(load_error)
        
        # Add source file information
        mesh_data['source_files'] = source_files if source_files else []
        mesh_data['source_file'] = source_files[0] if source_files else None  # Keep for backward compatibility
        if import_data_info:
            mesh_data['import_data'] = import_data_info
        
        # Always add the asset with all collected data
        static_meshes.append(mesh_data)
        
    except Exception as e:
        # Log errors for debugging, but try to save partial data
        try:
            partial_data = {
                'asset_name': str(asset.asset_name) if hasattr(asset, 'asset_name') else 'unknown',
                'error': str(e)
            }
            static_meshes.append(partial_data)
            errors.append(f"Error processing {partial_data['asset_name']}: {str(e)}")
        except:
            errors.append(f"Error processing unknown asset: {str(e)}")
        pass

# Write to JSON file
output_path = OUTPUT_FILE
with open(output_path, 'w') as f:
    json.dump(static_meshes, f, indent=2)

print(f"Found {len(static_meshes)} static meshes. Results written to {output_path}")

# Count how many have source files
with_source = sum(1 for m in static_meshes if m.get('source_files'))
print(f"  - {with_source} meshes have source file paths")
print(f"  - {len(static_meshes) - with_source} meshes have no source file path")
total_source_files = sum(len(m.get('source_files', [])) for m in static_meshes)
print(f"  - Total source files found: {total_source_files}")

# Print first few examples for debugging
if static_meshes:
    print("\nFirst 5 static meshes:")
    for i, mesh in enumerate(static_meshes[:5], 1):
        name = mesh.get('asset_name', 'Unknown')
        source_files = mesh.get('source_files', [])
        package_path = mesh.get('package_path', 'N/A')
        print(f"  {i}. {name}")
        print(f"      Package: {package_path}")
        if source_files:
            print(f"      Source files ({len(source_files)}): {', '.join(source_files[:3])}")
            if len(source_files) > 3:
                print(f"      ... and {len(source_files) - 3} more")
        else:
            print(f"      No source files")

if errors:
    print(f"\nEncountered {len(errors)} errors (first 5):")
    for error in errors[:5]:
        print(f"  - {error}")
