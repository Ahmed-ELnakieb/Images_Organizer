#!/usr/bin/env python3
"""
Simple verification script to check that all media consolidator functionality 
is properly integrated into the unified media manager.
"""

import os

def check_functionality(file_path):
    """Check if all media consolidator functionality exists in the file."""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Check for key methods
    required_methods = [
        'move_files_from_subfolders',
        'move_to_extension_folders_ui',
        'delete_selected_extensions',
        'convert_webp_to_jpg',
        'detect_faces'
    ]
    
    # Check for key UI elements
    required_ui_elements = [
        'consolidate_folder_path',
        'webp_quality',
        'face_folder_path'
    ]
    
    # Check for key UI components in the interface
    required_ui_components = [
        'Move Files from Subfolders',
        'Move to Extension Folders',
        'Convert WebP to JPG',
        'Detect Faces'
    ]
    
    print("Checking for required methods...")
    missing_methods = []
    for method in required_methods:
        if method in content:
            print(f"  ✅ Found method: {method}")
        else:
            print(f"  ❌ Missing method: {method}")
            missing_methods.append(method)
    
    print("\nChecking for required UI elements...")
    missing_ui_elements = []
    for element in required_ui_elements:
        if element in content:
            print(f"  ✅ Found UI element: {element}")
        else:
            print(f"  ❌ Missing UI element: {element}")
            missing_ui_elements.append(element)
    
    print("\nChecking for required UI components...")
    missing_ui_components = []
    for component in required_ui_components:
        if component in content:
            print(f"  ✅ Found UI component: {component}")
        else:
            print(f"  ❌ Missing UI component: {component}")
            missing_ui_components.append(component)
    
    # Overall result
    if not missing_methods and not missing_ui_elements and not missing_ui_components:
        print("\n🎉 SUCCESS: All media consolidator functionality is properly integrated!")
        return True
    else:
        print("\n❌ FAILURE: Some media consolidator functionality is missing.")
        if missing_methods:
            print(f"  Missing methods: {missing_methods}")
        if missing_ui_elements:
            print(f"  Missing UI elements: {missing_ui_elements}")
        if missing_ui_components:
            print(f"  Missing UI components: {missing_ui_components}")
        return False

def main():
    """Main verification function."""
    print("Verifying media consolidator integration...")
    
    # Path to the unified media manager file
    file_path = os.path.join(os.path.dirname(__file__), 'unified_media_manager.py')
    
    return check_functionality(file_path)

if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)