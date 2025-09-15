#!/usr/bin/env python3
"""
Test script to verify that all media consolidator functionality 
is properly integrated into the unified media manager.
"""

import unittest
import os
import sys
from unittest.mock import patch, MagicMock

# Add the current directory to the path so we can import the unified_media_manager
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

class TestMediaConsolidatorIntegration(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        pass
    
    def test_import_unified_media_manager(self):
        """Test that we can import the unified media manager."""
        try:
            import unified_media_manager
            self.assertTrue(True, "Successfully imported unified_media_manager")
        except ImportError as e:
            self.fail(f"Failed to import unified_media_manager: {e}")
    
    def test_media_consolidator_methods_exist(self):
        """Test that all media consolidator methods exist in the unified class."""
        import unified_media_manager
        
        # Create an instance of the unified media manager
        root = MagicMock()
        app = unified_media_manager.UnifiedMediaManager(root)
        
        # Check that all media consolidator methods exist
        methods_to_check = [
            'move_files_from_subfolders',
            'move_to_extension_folders_ui',
            'move_to_extension_folders',
            'delete_selected_extensions',
            'convert_webp_to_jpg',
            'detect_faces'
        ]
        
        for method_name in methods_to_check:
            self.assertTrue(
                hasattr(app, method_name),
                f"Method {method_name} not found in UnifiedMediaManager"
            )
    
    def test_ui_elements_exist(self):
        """Test that UI elements for media consolidator exist."""
        import unified_media_manager
        
        # Create an instance of the unified media manager
        root = MagicMock()
        app = unified_media_manager.UnifiedMediaManager(root)
        
        # Check that UI variables exist
        ui_vars_to_check = [
            'consolidate_folder_path',
            'extension_vars',
            'webp_quality',
            'webp_delete_originals',
            'webp_recursive',
            'face_folder_path',
            'face_recursive',
            'face_min_size',
            'face_confidence',
            'face_create_folder'
        ]
        
        for var_name in ui_vars_to_check:
            self.assertTrue(
                hasattr(app, var_name),
                f"UI variable {var_name} not found in UnifiedMediaManager"
            )
    
    def test_tab_structure(self):
        """Test that the tab structure includes media consolidator functionality."""
        import unified_media_manager
        
        # Check that the setup methods exist
        root = MagicMock()
        app = unified_media_manager.UnifiedMediaManager(root)
        
        # Check that setup methods exist
        setup_methods = [
            'setup_collection_tab',
            'setup_organizer_tab',
            'setup_rename_tab',
            'setup_consolidator_tab',
            'setup_advanced_tab'
        ]
        
        for method_name in setup_methods:
            self.assertTrue(
                hasattr(app, method_name),
                f"Setup method {method_name} not found in UnifiedMediaManager"
            )

if __name__ == '__main__':
    unittest.main()