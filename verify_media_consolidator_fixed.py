#!/usr/bin/env python3
"""
Verification script to check that all media consolidator functionality 
is properly integrated into the unified media manager.
"""

import ast
import os

def check_methods_in_class(file_path, class_name, expected_methods):
    """Check if expected methods exist in a class in the given file."""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Parse the Python file
    tree = ast.parse(content)
    
    # Find the class
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            # Get all method names in the class
            class_methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
            
            # Check if expected methods exist
            missing_methods = []
            for method in expected_methods:
                if method not in class_methods:
                    missing_methods.append(method)
            
            return missing_methods
    
    return expected_methods  # If class not found, all methods are missing

def check_variables_in_init(file_path, class_name, expected_variables):
    """Check if expected variables are initialized in the class __init__ method."""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Parse the Python file
    tree = ast.parse(content)
    
    # Find the class
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            # Look for __init__ method
            for method in node.body:
                if isinstance(method, ast.FunctionDef) and method.name == '__init__':
                    # Extract variable assignments in __init__
                    init_assignments = []
                    for stmt in ast.walk(method):
                        if isinstance(stmt, ast.Assign):
                            for target in stmt.targets:
                                if isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name):
                                    if target.value.id == 'self':
                                        init_assignments.append(target.attr)
                        # Also check for dictionary assignments
                        elif isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Attribute):
                            if isinstance(stmt.target.value, ast.Name) and stmt.target.value.id == 'self':
                                init_assignments.append(stmt.target.attr)
                    
                    # Check if expected variables are initialized
                    missing_vars = []
                    for var in expected_variables:
                        if var not in init_assignments:
                            missing_vars.append(var)
                    
                    return missing_vars
    
    return expected_variables  # If class or __init__ not found, all variables are missing

def main():
    """Main verification function."""
    print("Verifying media consolidator integration...")
    
    # Path to the unified media manager file
    file_path = os.path.join(os.path.dirname(__file__), 'unified_media_manager.py')
    class_name = 'UnifiedMediaManager'
    
    # Expected methods from the media consolidator
    expected_methods = [
        'move_files_from_subfolders',
        'move_to_extension_folders_ui',
        'move_to_extension_folders',
        'delete_selected_extensions',
        'convert_webp_to_jpg',
        'detect_faces',
        'get_file_extensions',
        'analyze_extensions'
    ]
    
    # Expected variables from the media consolidator
    expected_variables = [
        'consolidate_folder_path',
        'extension_vars',  # This is initialized as a dictionary
        'webp_quality',
        'webp_delete_originals',
        'webp_recursive',
        'face_folder_path',
        'face_recursive',
        'face_min_size',
        'face_confidence',
        'face_create_folder'
    ]
    
    # Check methods
    print("\nChecking methods...")
    missing_methods = check_methods_in_class(file_path, class_name, expected_methods)
    if missing_methods:
        print(f"❌ Missing methods: {missing_methods}")
    else:
        print("✅ All expected methods found")
    
    # Check variables
    print("\nChecking variables...")
    missing_vars = check_variables_in_init(file_path, class_name, expected_variables)
    if missing_vars:
        print(f"❌ Missing variables: {missing_vars}")
    else:
        print("✅ All expected variables found")
    
    # Overall result
    if not missing_methods and not missing_vars:
        print("\n🎉 SUCCESS: All media consolidator functionality is properly integrated!")
        return True
    else:
        print("\n❌ FAILURE: Some media consolidator functionality is missing.")
        return False

if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)