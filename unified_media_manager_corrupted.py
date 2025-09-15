#!/usr/bin/env python3
"""
Unified Media Management Tool
Combines image collection, prefix management, image organization, batch rename functionality,
and media consolidation features in one modern UI.

Developed & Designed by: ELnakieb
Contact: ahmedelnakieb95@gmail.com
"""

import os
import shutil
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from pathlib import Path
import logging
from datetime import datetime
import re
from collections import Counter

# Optional PIL support for EXIF data and WebP conversion
try:
    from PIL import Image, ExifTags
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("Note: PIL/Pillow not installed. EXIF-based features and WebP conversion will use fallback methods.")

# Optional OpenCV support for face detection
try:
    import cv2
    OPENCV_AVAILABLE = True
except ImportError:
    OPENCV_AVAILABLE = False
    print("Note: OpenCV not installed. Face detection features will be disabled.")

class UnifiedMediaManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Unified Media Management Tool")
        self.root.geometry("1000x800")
        self.root.minsize(900, 700)
        self.root.resizable(True, True)
        
        # Supported image extensions
        self.image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.tif', '.webp', '.ico', '.svg'}
        
        # Initialize variables
        self.init_variables()
        self.setup_logging()
        self.setup_ui()
        
    def init_variables(self):
        """Initialize all variables"""
        # Prefix Management
        self.folder_path = tk.StringVar()
        self.prefix_to_find = tk.StringVar(value="")
        self.replacement_text = tk.StringVar(value="")
        self.operation_mode = tk.StringVar(value="remove")
        self.include_subfolders = tk.BooleanVar(value=True)
        self.case_sensitive = tk.BooleanVar(value=False)
        self.preview_mode = tk.BooleanVar(value=True)
        
        # Image Collection
        self.source_dir = tk.StringVar(value=str(Path.cwd()))
        self.dest_folder_name = tk.StringVar(value="Images")
        self.collect_recursive = tk.BooleanVar(value=False)
        self.collect_action = tk.StringVar(value="move")
        self.ext_png = tk.BooleanVar(value=True)
        self.ext_jpg = tk.BooleanVar(value=True)
        self.ext_jpeg = tk.BooleanVar(value=True)
        self.custom_extensions = tk.StringVar(value="")
        
        # Image Organizer
        self.organize_source_dir = tk.StringVar()
        self.organize_method = tk.StringVar(value="date_taken")
        self.organize_include_subfolders = tk.BooleanVar(value=True)
        
        # Batch Rename
        self.rename_source_dir = tk.StringVar()
        self.rename_method = tk.StringVar(value="sequential")
        self.rename_pattern = tk.StringVar(value="IMG_")
        self.rename_start_number = tk.StringVar(value="1")
        self.rename_digits = tk.StringVar(value="3")
        self.find_text = tk.StringVar(value="")
        self.replace_text = tk.StringVar(value="")
        self.case_option = tk.StringVar(value="No Change")
        self.rename_include_subfolders = tk.BooleanVar(value=True)
        
        # Media Consolidator
        self.consolidate_folder_path = tk.StringVar()
        self.extension_vars = {}  # Dictionary to store checkbox variables for extensions
        self.webp_quality = tk.StringVar(value="90")
        self.webp_delete_originals = tk.BooleanVar(value=False)
        self.webp_recursive = tk.BooleanVar(value=True)
        
        # Face Detection
        self.face_folder_path = tk.StringVar()
        self.face_recursive = tk.BooleanVar(value=True)
        self.face_min_size = tk.StringVar(value="30")
        self.face_confidence = tk.StringVar(value="0.5")
        self.face_create_folder = tk.BooleanVar(value=True)
        
    def setup_logging(self):
        """Setup logging"""
        log_dir = Path(__file__).parent / "logs"
        log_dir.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = log_dir / f"unified_media_log_{timestamp}.txt"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def setup_ui(self):
        """Setup UI with tabs"""
        # Create main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights for resizing
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Unified Media Management Tool", 
                               font=('Arial', 18, 'bold'))
        title_label.grid(row=0, column=0, pady=(0, 5))
        
        # Credits
        credits_label = ttk.Label(main_frame, text="Developed & Designed by ELnakieb | ahmedelnakieb95@gmail.com", 
                                 font=('Arial', 9, 'italic'), foreground='gray')
        credits_label.grid(row=1, column=0, pady=(0, 15))
        
        # Notebook (tabbed interface)
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        main_frame.rowconfigure(2, weight=1)
        
        # Setup all tabs
        self.setup_home_tab()
        self.setup_collection_tab()
        self.setup_organizer_tab()
        self.setup_rename_tab()
        self.setup_consolidator_tab()
        self.setup_advanced_tab()
        
    def setup_home_tab(self):
        """Home/Overview tab"""
        frame = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(frame, text="🏠 Home")
        
        # Title
        title_label = ttk.Label(frame, text="Welcome to Unified Media Management Tool", 
                               font=('Arial', 16, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # Description
        desc_text = ("This application combines powerful media management tools in one easy-to-use interface.\n"
                    "Organize, rename, consolidate, and enhance your media files with these specialized tools:")
        desc_label = ttk.Label(frame, text=desc_text, font=('Arial', 10), wraplength=700)
        desc_label.pack(pady=(0, 20))
        
        # Features grid
        features_frame = ttk.Frame(frame)
        features_frame.pack(fill=tk.BOTH, expand=True)
        
        # Feature categories
        categories = [
            ("📂 Collection Tools", [
                "Move files from subfolders to main folder",
                "Collect scattered images into one location",
                "Move files to extension-based folders"
            ]),
            ("📊 Organization Tools", [
                "Sort images by date, dimensions, or file size",
                "Delete files by extension",
                "Auto-create folder structures"
            ]),
            ("📝 Rename Tools", [
                "Sequential numbering",
                "Date-based naming",
                "Find and replace text",
                "Case conversion"
            ]),
            ("🔧 Advanced Tools", [
                "Convert WebP images to JPG",
                "Detect faces in images (with OpenCV)",
                "Preview all operations before applying"
            ])
        ]
        
        # Create feature cards
        for i, (category, features) in enumerate(categories):
            row = i // 2
            col = i % 2
            
            card_frame = ttk.LabelFrame(features_frame, text=category, padding="10")
            card_frame.grid(row=row, column=col, padx=10, pady=10, sticky=(tk.W, tk.E, tk.N, tk.S))
            features_frame.columnconfigure(col, weight=1)
            features_frame.rowconfigure(row, weight=1)
            
            for j, feature in enumerate(features):
                feature_label = ttk.Label(card_frame, text=f"• {feature}", font=('Arial', 9))
                feature_label.pack(anchor=tk.W, pady=2)
        
        # Quick start
        quick_start_label = ttk.Label(frame, text="Quick Start: Select a tab above to begin using the tools", 
                                     font=('Arial', 10, 'italic'), foreground='blue')
        quick_start_label.pack(side=tk.BOTTOM, pady=(20, 0))
        
    def setup_collection_tab(self):
        """Collection tab"""
        frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(frame, text="📂 Collect & Consolidate")
        frame.columnconfigure(1, weight=1)
        
        # Notebook for sub-tabs
        collection_notebook = ttk.Notebook(frame)
        collection_notebook.grid(row=0, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        frame.rowconfigure(0, weight=1)
        
        # Sub-tab 1: Image Collection (from Unified Image Manager)
        self.setup_image_collection_subtab(collection_notebook)
        
        # Sub-tab 2: Media Consolidation (from Media File Consolidator)
        self.setup_media_consolidation_subtab(collection_notebook)
        
    def setup_image_collection_subtab(self, parent):
        """Image Collection sub-tab"""
        frame = ttk.Frame(parent, padding="15")
        parent.add(frame, text="Image Collection")
        frame.columnconfigure(1, weight=1)
        
        # Source folder
        ttk.Label(frame, text="Source Folder:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, pady=5)
        src_frame = ttk.Frame(frame)
        src_frame.grid(row=0, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        src_frame.columnconfigure(0, weight=1)
        ttk.Entry(src_frame, textvariable=self.source_dir, width=50).grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(5, 5))
        ttk.Button(src_frame, text="Browse", command=self.browse_source_folder).grid(row=0, column=1)
        
        # Destination
        ttk.Label(frame, text="Destination Folder:", font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(frame, textvariable=self.dest_folder_name, width=30).grid(row=1, column=1, sticky=tk.W, pady=5, padx=(5, 0))
        
        # Extensions
        ext_frame = ttk.LabelFrame(frame, text="Extensions", padding="10")
        ext_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        ttk.Checkbutton(ext_frame, text=".png", variable=self.ext_png).grid(row=0, column=0, sticky=tk.W)
        ttk.Checkbutton(ext_frame, text=".jpg", variable=self.ext_jpg).grid(row=0, column=1, sticky=tk.W)
        ttk.Checkbutton(ext_frame, text=".jpeg", variable=self.ext_jpeg).grid(row=0, column=2, sticky=tk.W)
        ttk.Label(ext_frame, text="Custom:").grid(row=1, column=0, sticky=tk.W, pady=(5, 0))
        ttk.Entry(ext_frame, textvariable=self.custom_extensions, width=30).grid(row=1, column=1, columnspan=2, sticky=tk.W, pady=(5, 0), padx=(5, 0))
        
        # Options
        opt_frame = ttk.LabelFrame(frame, text="Options", padding="10")
        opt_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        ttk.Checkbutton(opt_frame, text="Include Subfolders", variable=self.collect_recursive).pack(side=tk.LEFT)
        ttk.Label(opt_frame, text="Action:").pack(side=tk.LEFT, padx=(20, 5))
        ttk.Radiobutton(opt_frame, text="Move", value="move", variable=self.collect_action).pack(side=tk.LEFT)
        ttk.Radiobutton(opt_frame, text="Copy", value="copy", variable=self.collect_action).pack(side=tk.LEFT)
        
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=4, column=0, columnspan=3, pady=20)
        ttk.Button(btn_frame, text="🔍 Preview", command=self.preview_collection).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="▶️ Run Collection", command=self.run_collection).pack(side=tk.LEFT, padx=5)
        
        # Results
        ttk.Label(frame, text="Results:").grid(row=5, column=0, sticky=tk.W, pady=(10, 5))
        self.collection_results = scrolledtext.ScrolledText(frame, height=8, width=80)
        self.collection_results.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        frame.rowconfigure(6, weight=1)
        
    def setup_media_consolidation_subtab(self, parent):
        """Media Consolidation sub-tab"""
        frame = ttk.Frame(parent, padding="15")
        parent.add(frame, text="Folder Consolidation")
        frame.columnconfigure(1, weight=1)
        
        # Folder selection
        ttk.Label(frame, text="Folder:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, pady=5)
        folder_frame = ttk.Frame(frame)
        folder_frame.grid(row=0, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        folder_frame.columnconfigure(0, weight=1)
        ttk.Entry(folder_frame, textvariable=self.consolidate_folder_path, width=50).grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(5, 5))
        ttk.Button(folder_frame, text="Browse", command=self.browse_consolidate_folder).grid(row=0, column=1)
        
        # Action buttons
        action_frame = ttk.Frame(frame)
        action_frame.grid(row=1, column=0, columnspan=3, pady=20)
        
        ttk.Button(action_frame, text="Move Files from Subfolders", 
                  command=self.move_files_from_subfolders).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="Move to Extension Folders", 
                  command=self.move_to_extension_folders_ui).pack(side=tk.LEFT, padx=5)
        
        # Results
        ttk.Label(frame, text="Results:").grid(row=2, column=0, sticky=tk.W, pady=(10, 5))
        self.consolidate_results = scrolledtext.ScrolledText(frame, height=10, width=80)
        self.consolidate_results.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        frame.rowconfigure(3, weight=1)
        
    def setup_organizer_tab(self):
        """Image organizer tab"""
        frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(frame, text="📊 Organize & Sort")
        frame.columnconfigure(1, weight=1)
        
        # Notebook for sub-tabs
        organizer_notebook = ttk.Notebook(frame)
        organizer_notebook.grid(row=0, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        frame.rowconfigure(0, weight=1)
        
        # Sub-tab 1: Image Organization (from Unified Image Manager)
        self.setup_image_organization_subtab(organizer_notebook)
        
        # Sub-tab 2: File Deletion (from Media File Consolidator)
        self.setup_file_deletion_subtab(organizer_notebook)
        
    def setup_image_organization_subtab(self, parent):
        """Image Organization sub-tab"""
        frame = ttk.Frame(parent, padding="15")
        parent.add(frame, text="Image Organization")
        frame.columnconfigure(1, weight=1)
        
        # Folder
        ttk.Label(frame, text="Source Folder:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, pady=5)
        src_frame = ttk.Frame(frame)
        src_frame.grid(row=0, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        src_frame.columnconfigure(0, weight=1)
        ttk.Entry(src_frame, textvariable=self.organize_source_dir, width=50).grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(5, 5))
        ttk.Button(src_frame, text="Browse", command=self.browse_organize_folder).grid(row=0, column=1)
        
        # Method
        method_frame = ttk.LabelFrame(frame, text="Organization Method", padding="10")
        method_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Radiobutton(method_frame, text="Sort by Date Taken (EXIF)", variable=self.organize_method, value="date_taken").pack(anchor=tk.W, pady=2)
        ttk.Radiobutton(method_frame, text="Organize by Dimensions (Landscape/Portrait)", variable=self.organize_method, value="dimensions").pack(anchor=tk.W, pady=2)
        ttk.Radiobutton(method_frame, text="Group by File Size Ranges", variable=self.organize_method, value="file_size").pack(anchor=tk.W, pady=2)
        ttk.Radiobutton(method_frame, text="Sort by Creation/Modified Date", variable=self.organize_method, value="creation_date").pack(anchor=tk.W, pady=2)
        
        # Options
        ttk.Checkbutton(frame, text="Include Subfolders", variable=self.organize_include_subfolders).grid(row=2, column=0, columnspan=3, sticky=tk.W, pady=10)
        
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=3, column=0, columnspan=3, pady=20)
        ttk.Button(btn_frame, text="🔍 Preview Organization", command=lambda: self.organize_images(preview=True)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📁 Organize Images", command=lambda: self.organize_images(preview=False)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗑️ Clear", command=self.clear_organizer_log).pack(side=tk.LEFT, padx=5)
        
        # Results
        ttk.Label(frame, text="Results:").grid(row=4, column=0, sticky=tk.W, pady=(10, 5))
        self.organizer_results = scrolledtext.ScrolledText(frame, height=8, width=80)
        self.organizer_results.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        frame.rowconfigure(5, weight=1)
        
    def setup_file_deletion_subtab(self, parent):
        """File Deletion sub-tab"""
        frame = ttk.Frame(parent, padding="15")
        parent.add(frame, text="Delete by Extension")
        frame.columnconfigure(1, weight=1)
        
        # Folder selection
        ttk.Label(frame, text="Folder:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, pady=5)
        folder_frame = ttk.Frame(frame)
        folder_frame.grid(row=0, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        folder_frame.columnconfigure(0, weight=1)
        ttk.Entry(folder_frame, textvariable=self.consolidate_folder_path, width=50).grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(5, 5))
        ttk.Button(folder_frame, text="Browse", command=self.browse_consolidate_folder).grid(row=0, column=1)
        
        # Analyze button
        analyze_btn = ttk.Button(frame, text="Analyze Extensions", command=self.analyze_extensions)
        analyze_btn.grid(row=1, column=0, columnspan=3, pady=10)
        
        # Extensions frame
        self.extensions_frame = ttk.LabelFrame(frame, text="File Extensions", padding="10")
        self.extensions_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        frame.rowconfigure(2, weight=1)
        
        # Create extensions treeview
        self.create_extensions_treeview()
        
        # Delete button
        delete_btn = ttk.Button(frame, text="Delete Selected Extensions", 
                               command=self.delete_selected_extensions, 
                               style="Accent.TButton")
        delete_btn.grid(row=3, column=0, columnspan=3, pady=10)
        delete_btn.config(state=tk.DISABLED)
        self.delete_button = delete_btn
        
        # Results
        ttk.Label(frame, text="Results:").grid(row=4, column=0, sticky=tk.W, pady=(10, 5))
        self.delete_results = scrolledtext.ScrolledText(frame, height=6, width=80)
        self.delete_results.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        frame.rowconfigure(5, weight=1)
        
    def setup_rename_tab(self):
        """Batch rename tab"""
        frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(frame, text="📝 Rename & Modify")
        frame.columnconfigure(1, weight=1)
        
        # Notebook for sub-tabs
        rename_notebook = ttk.Notebook(frame)
        rename_notebook.grid(row=0, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        frame.rowconfigure(0, weight=1)
        
        # Sub-tab 1: Batch Rename (from Unified Image Manager)
        self.setup_batch_rename_subtab(rename_notebook)
        
        # Sub-tab 2: Prefix Management (from Unified Image Manager)
        self.setup_prefix_management_subtab(rename_notebook)
        
        # Sub-tab 3: WebP Conversion (from Media File Consolidator)
        self.setup_webp_conversion_subtab(rename_notebook)
        
    def setup_batch_rename_subtab(self, parent):
        """Batch Rename sub-tab"""
        frame = ttk.Frame(parent, padding="15")
        parent.add(frame, text="Batch Rename")
        frame.columnconfigure(1, weight=1)
        
        # Folder
        ttk.Label(frame, text="Source Folder:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, pady=5)
        src_frame = ttk.Frame(frame)
        src_frame.grid(row=0, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        src_frame.columnconfigure(0, weight=1)
        ttk.Entry(src_frame, textvariable=self.rename_source_dir, width=50).grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(5, 5))
        ttk.Button(src_frame, text="Browse", command=self.browse_rename_folder).grid(row=0, column=1)
        
        # Method
        method_frame = ttk.LabelFrame(frame, text="Rename Method", padding="10")
        method_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Sequential
        ttk.Radiobutton(method_frame, text="Sequential Numbering", variable=self.rename_method, 
                       value="sequential", command=self.on_rename_method_change).grid(row=0, column=0, sticky=tk.W, pady=2)
        seq_frame = ttk.Frame(method_frame)
        seq_frame.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=2, padx=(20, 0))
        ttk.Label(seq_frame, text="Pattern:").pack(side=tk.LEFT)
        self.pattern_entry = ttk.Entry(seq_frame, textvariable=self.rename_pattern, width=8)
        self.pattern_entry.pack(side=tk.LEFT, padx=2)
        ttk.Label(seq_frame, text="Start:").pack(side=tk.LEFT, padx=(5, 0))
        self.start_entry = ttk.Entry(seq_frame, textvariable=self.rename_start_number, width=5)
        self.start_entry.pack(side=tk.LEFT, padx=2)
        ttk.Label(seq_frame, text="Digits:").pack(side=tk.LEFT, padx=(5, 0))
        self.digits_entry = ttk.Entry(seq_frame, textvariable=self.rename_digits, width=3)
        self.digits_entry.pack(side=tk.LEFT, padx=2)
        
        # Date-based
        ttk.Radiobutton(method_frame, text="Date-based Naming (EXIF)", variable=self.rename_method, 
                       value="date_based", command=self.on_rename_method_change).grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=2)
        
        # Find & Replace
        ttk.Radiobutton(method_frame, text="Find & Replace", variable=self.rename_method, 
                       value="find_replace", command=self.on_rename_method_change).grid(row=2, column=0, sticky=tk.W, pady=2)
        replace_frame = ttk.Frame(method_frame)
        replace_frame.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=2, padx=(20, 0))
        ttk.Label(replace_frame, text="Find:").pack(side=tk.LEFT)
        self.find_entry = ttk.Entry(replace_frame, textvariable=self.find_text, width=10, state="disabled")
        self.find_entry.pack(side=tk.LEFT, padx=2)
        ttk.Label(replace_frame, text="Replace:").pack(side=tk.LEFT, padx=(5, 0))
        self.replace_entry = ttk.Entry(replace_frame, textvariable=self.replace_text, width=10, state="disabled")
        self.replace_entry.pack(side=tk.LEFT, padx=2)
        
        # Case conversion
        ttk.Radiobutton(method_frame, text="Case Conversion", variable=self.rename_method, 
                       value="case_convert", command=self.on_rename_method_change).grid(row=3, column=0, sticky=tk.W, pady=2)
        case_frame = ttk.Frame(method_frame)
        case_frame.grid(row=3, column=1, sticky=tk.W, pady=2, padx=(20, 0))
        self.case_combo = ttk.Combobox(case_frame, textvariable=self.case_option, width=12, state="disabled")
        self.case_combo['values'] = ('UPPERCASE', 'lowercase', 'Title Case', 'No Change')
        self.case_combo.pack(side=tk.LEFT)
        
        # Options
        ttk.Checkbutton(frame, text="Include Subfolders", variable=self.rename_include_subfolders).grid(row=2, column=0, columnspan=3, sticky=tk.W, pady=10)
        
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=3, column=0, columnspan=3, pady=20)
        ttk.Button(btn_frame, text="🔍 Preview Rename", command=lambda: self.batch_rename_images(preview=True)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="✏️ Apply Rename", command=lambda: self.batch_rename_images(preview=False)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗑️ Clear", command=self.clear_rename_log).pack(side=tk.LEFT, padx=5)
        
        # Results
        ttk.Label(frame, text="Results:").grid(row=4, column=0, sticky=tk.W, pady=(10, 5))
        self.rename_results = scrolledtext.ScrolledText(frame, height=8, width=80)
        self.rename_results.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        frame.rowconfigure(5, weight=1)
        
        # Initialize
        self.on_rename_method_change()
        
    def setup_prefix_management_subtab(self, parent):
        """Prefix Management sub-tab"""
        frame = ttk.Frame(parent, padding="15")
        parent.add(frame, text="Prefix Management")
        frame.columnconfigure(1, weight=1)
        
        # Folder
        ttk.Label(frame, text="Select Folder:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, pady=5)
        folder_frame = ttk.Frame(frame)
        folder_frame.grid(row=0, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        folder_frame.columnconfigure(0, weight=1)
        ttk.Entry(folder_frame, textvariable=self.folder_path, width=50).grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(5, 5))
        ttk.Button(folder_frame, text="Browse", command=self.browse_folder).grid(row=0, column=1)
        
        # Operation
        op_frame = ttk.LabelFrame(frame, text="Operation", padding="10")
        op_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        op_frame.columnconfigure(1, weight=1)
        
        ttk.Label(op_frame, text="Find Prefix:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Entry(op_frame, textvariable=self.prefix_to_find, width=30).grid(row=0, column=1, sticky=tk.W, pady=5, padx=(5, 0))
        
        ttk.Radiobutton(op_frame, text="Remove prefix", variable=self.operation_mode, 
                       value="remove", command=self.on_prefix_mode_change).grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=2)
        ttk.Radiobutton(op_frame, text="Replace prefix with:", variable=self.operation_mode, 
                       value="replace", command=self.on_prefix_mode_change).grid(row=2, column=0, sticky=tk.W, pady=2)
        
        self.replacement_entry = ttk.Entry(op_frame, textvariable=self.replacement_text, width=30, state="disabled")
        self.replacement_entry.grid(row=2, column=1, sticky=tk.W, pady=2, padx=(5, 0))
        
        # Options
        opt_frame = ttk.LabelFrame(frame, text="Options", padding="10")
        opt_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        ttk.Checkbutton(opt_frame, text="Include Subfolders", variable=self.include_subfolders).pack(side=tk.LEFT)
        ttk.Checkbutton(opt_frame, text="Case Sensitive", variable=self.case_sensitive).pack(side=tk.LEFT, padx=(20, 0))
        
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=3, column=0, columnspan=3, pady=20)
        ttk.Button(btn_frame, text="🔍 Preview", command=lambda: self.process_images(preview=True)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="▶️ Apply Changes", command=lambda: self.process_images(preview=False)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗑️ Clear", command=self.clear_prefix_log).pack(side=tk.LEFT, padx=5)
        
        # Results
        ttk.Label(frame, text="Results:").grid(row=4, column=0, sticky=tk.W, pady=(10, 5))
        self.prefix_results = scrolledtext.ScrolledText(frame, height=8, width=80)
        self.prefix_results.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        frame.rowconfigure(5, weight=1)
        
    def setup_webp_conversion_subtab(self, parent):
        """WebP Conversion sub-tab"""
        frame = ttk.Frame(parent, padding="15")
        parent.add(frame, text="WebP to JPG Conversion")
        frame.columnconfigure(1, weight=1)
        
        # Description
        desc_label = ttk.Label(frame, text="Convert WebP images to JPG format", 
                              font=('Arial', 10, 'bold'))
        desc_label.grid(row=0, column=0, columnspan=3, pady=(0, 15))
        
        # Folder selection
        ttk.Label(frame, text="Folder:", font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky=tk.W, pady=5)
        folder_frame = ttk.Frame(frame)
        folder_frame.grid(row=1, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        folder_frame.columnconfigure(0, weight=1)
        ttk.Entry(folder_frame, textvariable=self.consolidate_folder_path, width=50).grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(5, 5))
        ttk.Button(folder_frame, text="Browse", command=self.browse_consolidate_folder).grid(row=0, column=1)
        
        # Options frame
        options_frame = ttk.LabelFrame(frame, text="Conversion Options", padding="10")
        options_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        # Quality slider
        quality_frame = ttk.Frame(options_frame)
        quality_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(quality_frame, text="JPG Quality (1-100):").pack(side=tk.LEFT)
        quality_scale = ttk.Scale(quality_frame, from_=1, to=100, orient=tk.HORIZONTAL, 
                                 variable=self.webp_quality, length=200)
        quality_scale.pack(side=tk.RIGHT, fill=tk.X, expand=True)
        
        # Quality value display
        quality_value = ttk.Label(quality_frame, textvariable=self.webp_quality)
        quality_value.pack(side=tk.RIGHT, padx=(10, 0))
        
        # Checkboxes
        ttk.Checkbutton(options_frame, text="Process subfolders recursively", 
                       variable=self.webp_recursive).pack(anchor=tk.W, pady=5)
        ttk.Checkbutton(options_frame, text="Delete original WebP files after conversion", 
                       variable=self.webp_delete_originals).pack(anchor=tk.W, pady=5)
        
        # Warning label
        warning_label = ttk.Label(frame, text="Note: This operation cannot be undone. Make sure you have a backup.", 
                                 foreground="red", wraplength=500)
        warning_label.grid(row=3, column=0, columnspan=3, pady=10)
        
        # Convert button
        convert_btn = ttk.Button(frame, text="Convert WebP to JPG", 
                                command=self.convert_webp_to_jpg, 
                                style="Accent.TButton")
        convert_btn.grid(row=4, column=0, columnspan=3, pady=20)
        
        # Results
        ttk.Label(frame, text="Results:").grid(row=5, column=0, sticky=tk.W, pady=(10, 5))
        self.webp_results = scrolledtext.ScrolledText(frame, height=8, width=80)
        self.webp_results.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        frame.rowconfigure(6, weight=1)
        
    def setup_consolidator_tab(self):
        """Consolidator tab (additional features from Media File Consolidator)"""
        frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(frame, text="🔧 Consolidator Tools")
        frame.columnconfigure(1, weight=1)
        
        # Description
        desc_label = ttk.Label(frame, text="Additional media consolidation tools", 
                              font=('Arial', 12, 'bold'))
        desc_label.pack(pady=(0, 20))
        
        # This tab will be used for any additional tools that don't fit in other tabs
        info_label = ttk.Label(frame, text="Tools that don't fit in other categories will be added here.", 
                              font=('Arial', 10))
        info_label.pack()
        
    def setup_advanced_tab(self):
        """Advanced tab (face detection and other advanced features)"""
        frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(frame, text="🔬 Advanced Tools")
        frame.columnconfigure(1, weight=1)
        
        # Notebook for sub-tabs
        advanced_notebook = ttk.Notebook(frame)
        advanced_notebook.grid(row=0, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        frame.rowconfigure(0, weight=1)
        
        # Sub-tab 1: Face Detection (from Media File Consolidator)
        self.setup_face_detection_subtab(advanced_notebook)
        
        # Add more advanced tools here as needed
        
    def setup_face_detection_subtab(self, parent):
        """Face Detection sub-tab"""
        if not OPENCV_AVAILABLE:
            # If OpenCV is not available, show a message
            frame = ttk.Frame(parent, padding="15")
            parent.add(frame, text="Face Detection")
            
            message = ttk.Label(frame, text="OpenCV is not installed. Face detection features are disabled.\n\n" +
                               "To enable face detection, please install OpenCV:\n" +
                               "pip install opencv-python",
                               font=('Arial', 10), foreground="red")
            message.pack(expand=True)
            return
        
        frame = ttk.Frame(parent, padding="15")
        parent.add(frame, text="Face Detection")
        frame.columnconfigure(1, weight=1)
        
        # Description
        desc_label = ttk.Label(frame, text="Detect faces in images and organize them", 
                              font=('Arial', 10, 'bold'))
        desc_label.grid(row=0, column=0, columnspan=3, pady=(0, 15))
        
        # Folder selection
        ttk.Label(frame, text="Folder:", font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky=tk.W, pady=5)
        folder_frame = ttk.Frame(frame)
        folder_frame.grid(row=1, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        folder_frame.columnconfigure(0, weight=1)
        ttk.Entry(folder_frame, textvariable=self.face_folder_path, width=50).grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(5, 5))
        ttk.Button(folder_frame, text="Browse", command=self.browse_face_folder).grid(row=0, column=1)
        
        # Options frame
        options_frame = ttk.LabelFrame(frame, text="Detection Options", padding="10")
        options_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        # Checkboxes
        ttk.Checkbutton(options_frame, text="Process subfolders recursively", 
                       variable=self.face_recursive).pack(anchor=tk.W, pady=5)
        ttk.Checkbutton(options_frame, text="Create 'faces' folder and copy images there", 
                       variable=self.face_create_folder).pack(anchor=tk.W, pady=5)
        
        # Min face size
        min_size_frame = ttk.Frame(options_frame)
        min_size_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(min_size_frame, text="Minimum Face Size (px):").pack(side=tk.LEFT)
        min_size_scale = ttk.Scale(min_size_frame, from_=10, to=100, orient=tk.HORIZONTAL, 
                                  variable=self.face_min_size, length=200)
        min_size_scale.pack(side=tk.RIGHT, fill=tk.X, expand=True)
        
        # Min size value display
        min_size_value = ttk.Label(min_size_frame, textvariable=self.face_min_size)
        min_size_value.pack(side=tk.RIGHT, padx=(10, 0))
        
        # Confidence threshold
        conf_frame = ttk.Frame(options_frame)
        conf_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(conf_frame, text="Detection Confidence (0.1-0.9):").pack(side=tk.LEFT)
        conf_scale = ttk.Scale(conf_frame, from_=0.1, to=0.9, orient=tk.HORIZONTAL, 
                              variable=self.face_confidence, length=200)
        conf_scale.pack(side=tk.RIGHT, fill=tk.X, expand=True)
        
        # Confidence value display
        conf_value = ttk.Label(conf_frame, textvariable=self.face_confidence)
        conf_value.pack(side=tk.RIGHT, padx=(10, 0))
        
        # Detect button
        detect_btn = ttk.Button(frame, text="Detect Faces", 
                               command=self.detect_faces, 
                               style="Accent.TButton")
        detect_btn.grid(row=3, column=0, columnspan=3, pady=20)
        
        # Results
        ttk.Label(frame, text="Results:").grid(row=4, column=0, sticky=tk.W, pady=(10, 5))
        self.face_results = scrolledtext.ScrolledText(frame, height=8, width=80)
        self.face_results.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        frame.rowconfigure(5, weight=1)
        
    # ===== UI HELPER METHODS =====
    
    def create_extensions_treeview(self):
        """Create the treeview for displaying file extensions"""
        # Frame for treeview and scrollbar
        tree_frame = ttk.Frame(self.extensions_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create treeview with columns
        self.extensions_tree = ttk.Treeview(tree_frame, columns=("Extension", "Count"), show="headings", selectmode="extended")
        
        # Define columns
        self.extensions_tree.heading("Extension", text="Extension")
        self.extensions_tree.heading("Count", text="Count")
        
        self.extensions_tree.column("Extension", width=150)
        self.extensions_tree.column("Count", width=100)
        
        # Add scrollbar
        tree_scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.extensions_tree.yview)
        self.extensions_tree.configure(yscrollcommand=tree_scrollbar.set)
        
        # Pack treeview and scrollbar
        self.extensions_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
    def update_extensions_treeview(self, extension_counts):
        """Update the treeview with extension data"""
        # Clear existing items
        for item in self.extensions_tree.get_children():
            self.extensions_tree.delete(item)
        
        # Clear checkbox vars
        self.extension_vars = {}
        
        # Add extensions to treeview
        for ext, count in sorted(extension_counts.items(), key=lambda x: x[0]):
            # Create a variable for the checkbox
            var = tk.BooleanVar(value=False)
            self.extension_vars[ext] = var
            
            # Insert the item
            self.extensions_tree.insert("", "end", values=(ext, count))
        
        # Enable delete button if we have extensions
        if extension_counts:
            self.delete_button.config(state=tk.NORMAL)
        else:
            self.delete_button.config(state=tk.DISABLED)
    
    # ===== BROWSE METHODS =====
    
    def browse_source_folder(self):
        folder = filedialog.askdirectory(title="Select source folder")
        if folder:
            self.source_dir.set(folder)
    
    def browse_folder(self):
        folder = filedialog.askdirectory(title="Select folder containing images")
        if folder:
            self.folder_path.set(folder)
    
    def browse_organize_folder(self):
        folder = filedialog.askdirectory(title="Select folder to organize")
        if folder:
            self.organize_source_dir.set(folder)
    
    def browse_rename_folder(self):
        folder = filedialog.askdirectory(title="Select folder for batch rename")
        if folder:
            self.rename_source_dir.set(folder)
    
    def browse_consolidate_folder(self):
        folder = filedialog.askdirectory(title="Select folder for consolidation")
        if folder:
            self.consolidate_folder_path.set(folder)
    
    def browse_face_folder(self):
        folder = filedialog.askdirectory(title="Select folder for face detection")
        if folder:
            self.face_folder_path.set(folder)
    
    # ===== COLLECTION TAB METHODS =====
    
    def normalize_extensions(self, checked, custom):
        exts = set(x.lower() for x in checked if x)
        if custom.strip():
            parts = [p.strip().lower() for p in custom.split(",") if p.strip()]
            for p in parts:
                if not p.startswith("."):
                    p = "." + p
                exts.add(p)
        return exts or {".png", ".jpg", ".jpeg"}
    
    def get_candidate_files(self, root, exts, recursive, target_dir):
        files = []
        iterator = root.rglob("*") if recursive else root.glob("*")
        for p in iterator:
            if not p.is_file():
                continue
            try:
                p.relative_to(target_dir)
                continue
            except ValueError:
                pass
            if p.suffix.lower() in exts:
                files.append(p)
        return files
    
    def preview_collection(self):
        self.run_collection(preview=True)
    
    def run_collection(self, preview=False):
        self.collection_results.delete(1.0, tk.END)
        
        source_path = Path(self.source_dir.get().strip())
        folder_name = self.dest_folder_name.get().strip()
        
        if not folder_name:
            messagebox.showerror("Error", "Destination folder name cannot be empty.")
            return
        if not source_path.exists():
            messagebox.showerror("Error", "Source folder does not exist.")
            return
        
        target_dir = source_path / folder_name
        
        checked = []
        if self.ext_png.get(): checked.append(".png")
        if self.ext_jpg.get(): checked.append(".jpg")
        if self.ext_jpeg.get(): checked.append(".jpeg")
        
        exts = self.normalize_extensions(checked, self.custom_extensions.get())
        candidates = self.get_candidate_files(source_path, exts, self.collect_recursive.get(), target_dir)
        
        if not candidates:
            self.log_collection("No matching images found.")
            return
        
        mode_text = "PREVIEW MODE" if preview else "EXECUTING"
        self.log_collection(f"=== {mode_text} ===")
        self.log_collection(f"Found {len(candidates)} files")
        
        if not preview:
            target_dir.mkdir(parents=True, exist_ok=True)
            count = 0
            for src in candidates:
                try:
                    dst = target_dir / src.name
                    if dst.exists():
                        stem = src.stem
                        suffix = src.suffix
                        idx = 1
                        while dst.exists():
                            dst = target_dir / f"{stem}_{idx}{suffix}"
                            idx += 1
                    
                    if self.collect_action.get() == "move":
                        shutil.move(str(src), str(dst))
                    else:
                        shutil.copy2(str(src), str(dst))
                    count += 1
                    self.log_collection(f"✅ {self.collect_action.get().title()}d: {src.name}")
                except Exception as e:
                    self.log_collection(f"❌ Error: {src.name} - {e}")
            
            messagebox.showinfo("Success", f"Successfully {self.collect_action.get()}d {count} files!")
        else:
            for src in candidates:
                self.log_collection(f"➤ {src.name}")
    
    def log_collection(self, message):
        self.collection_results.insert(tk.END, message + "\n")
        self.collection_results.see(tk.END)
        self.root.update_idletasks()
    
    # ===== PREFIX TAB METHODS =====
    
    def on_prefix_mode_change(self):
        if self.operation_mode.get() == "replace":
            self.replacement_entry.config(state="normal")
        else:
            self.replacement_entry.config(state="disabled")
            self.replacement_text.set("")
    
    def process_images(self, preview=True):
        folder_path = self.folder_path.get().strip()
        prefix = self.prefix_to_find.get().strip()
        
        if not folder_path:
            messagebox.showerror("Error", "Please select a folder")
            return
        if not prefix:
            messagebox.showerror("Error", "Please enter a prefix")
            return
        if self.operation_mode.get() == "replace" and not self.replacement_text.get().strip():
            messagebox.showerror("Error", "Please enter replacement text")
            return
        
        self.prefix_results.delete(1.0, tk.END)
        
        files = self.get_image_files(Path(folder_path))
        if not files:
            self.log_prefix("No image files found.")
            return
        
        files_to_rename = []
        for file_path in files:
            old_name = file_path.name
            if self.should_rename_file(old_name, prefix):
                new_name = self.get_new_filename(old_name, prefix)
                if new_name != old_name:
                    files_to_rename.append((file_path, new_name, old_name))
        
        if not files_to_rename:
            self.log_prefix(f"No files found with prefix '{prefix}'")
            return
        
        mode_text = "PREVIEW MODE" if preview else "APPLYING CHANGES"
        self.log_prefix(f"=== {mode_text} ===")
        self.log_prefix(f"Found {len(files_to_rename)} files to rename")
        
        count = 0
        for file_path, new_name, old_name in files_to_rename:
            self.log_prefix(f"➤ '{old_name}' → '{new_name}'")
            
            if not preview:
                try:
                    new_path = file_path.parent / new_name
                    if new_path.exists():
                        self.log_prefix(f"   ⚠️ Target exists, skipping")
                        continue
                    file_path.rename(new_path)
                    self.log_prefix(f"   ✅ Renamed")
                    count += 1
                except Exception as e:
                    self.log_prefix(f"   ❌ Error: {e}")
        
        if not preview and count > 0:
            messagebox.showinfo("Success", f"Successfully renamed {count} files!")
    
    def get_image_files(self, folder_path):
        files = []
        if self.include_subfolders.get():
            for file_path in folder_path.rglob("*"):
                if file_path.is_file() and file_path.suffix.lower() in self.image_extensions:
                    files.append(file_path)
        else:
            for file_path in folder_path.iterdir():
                if file_path.is_file() and file_path.suffix.lower() in self.image_extensions:
                    files.append(file_path)
        return sorted(files)
    
    def should_rename_file(self, filename, prefix):
        if self.case_sensitive.get():
            return filename.startswith(prefix)
        else:
            return filename.lower().startswith(prefix.lower())
    
    def get_new_filename(self, old_filename, prefix):
        if not self.should_rename_file(old_filename, prefix):
            return old_filename
        
        if self.operation_mode.get() == "replace":
            replacement = self.replacement_text.get().strip()
            if self.case_sensitive.get():
                if old_filename.startswith(prefix):
                    remainder = old_filename[len(prefix):]
                    return replacement + remainder
            else:
                if old_filename.lower().startswith(prefix.lower()):
                    remainder = old_filename[len(prefix):]
                    return replacement + remainder
        else:
            # Remove prefix
            if self.case_sensitive.get():
                if old_filename.startswith(prefix):
                    new_name = old_filename[len(prefix):]
            else:
                if old_filename.lower().startswith(prefix.lower()):
                    new_name = old_filename[len(prefix):]
                else:
                    return old_filename
            
            new_name = new_name.lstrip("_- ")
            if not new_name or new_name.startswith('.'):
                new_name = "image" + new_name
            return new_name
        
        return old_filename
    
    def log_prefix(self, message):
        self.prefix_results.insert(tk.END, message + "\n")
        self.prefix_results.see(tk.END)
        self.root.update_idletasks()
    
    def clear_prefix_log(self):
        self.prefix_results.delete(1.0, tk.END)
    
    # ===== ORGANIZER TAB METHODS =====
    
    def get_exif_date(self, image_path):
        if not PIL_AVAILABLE:
            return None
        try:
            with Image.open(image_path) as img:
                exif = img._getexif()
                if exif is not None:
                    for tag, value in exif.items():
                        if ExifTags.TAGS.get(tag) == 'DateTime':
                            return datetime.strptime(value, '%Y:%m:%d %H:%M:%S')
        except:
            pass
        return None
    
    def get_image_dimensions(self, image_path):
        if not PIL_AVAILABLE:
            return None
        try:
            with Image.open(image_path) as img:
                return img.size
        except:
            pass
        return None
    
    def organize_images(self, preview=False):
        source_path = Path(self.organize_source_dir.get().strip())
        if not source_path.exists():
            messagebox.showerror("Error", "Source folder does not exist.")
            return
        
        self.organizer_results.delete(1.0, tk.END)
        
        files = self.get_organize_image_files(source_path)
        if not files:
            self.log_organizer("No image files found.")
            return
        
        method = self.organize_method.get()
        organized = {}
        
        for file in files:
            try:
                if method == "date_taken":
                    date = self.get_exif_date(file)
                    if date:
                        folder = f"{date.year}-{date.month:02d}"
                    else:
                        mod_time = datetime.fromtimestamp(file.stat().st_mtime)
                        folder = f"{mod_time.year}-{mod_time.month:02d}_NoEXIF"
                
                elif method == "dimensions":
                    dims = self.get_image_dimensions(file)
                    if dims:
                        w, h = dims
                        folder = "Landscape" if w > h else "Portrait" if h > w else "Square"
                    else:
                        folder = "Unknown_Dimensions"
                
                elif method == "file_size":
                    size_mb = file.stat().st_size / (1024 * 1024)
                    if size_mb < 1:
                        folder = "Small (< 1MB)"
                    elif size_mb < 5:
                        folder = "Medium (1-5MB)"
                    else:
                        folder = "Large (> 5MB)"
                
                else:  # creation_date
                    ctime = datetime.fromtimestamp(file.stat().st_ctime)
                    folder = f"{ctime.year}-{ctime.month:02d}"
                
                if folder not in organized:
                    organized[folder] = []
                organized[folder].append(file)
                
            except Exception as e:
                self.log_organizer(f"❌ Error processing {file.name}: {e}")
        
        mode_text = "PREVIEW MODE" if preview else "ORGANIZING"
        self.log_organizer(f"=== {mode_text} ===")
        
        total_moved = 0
        for folder, files in organized.items():
            self.log_organizer(f"📁 {folder}/ ({len(files)} files)")
            
            if not preview:
                target_dir = source_path / folder
                target_dir.mkdir(exist_ok=True)
                
                for file in files:
                    try:
                        target = target_dir / file.name
                        counter = 1
                        while target.exists():
                            stem = file.stem
                            suffix = file.suffix
                            target = target_dir / f"{stem}_{counter}{suffix}"
                            counter += 1
                        
                        shutil.move(str(file), str(target))
                        total_moved += 1
                        self.log_organizer(f"   ✅ Moved {file.name}")
                    except Exception as e:
                        self.log_organizer(f"   ❌ Error: {e}")
            else:
                for file in files[:3]:  # Show first 3 as preview
                    self.log_organizer(f"   ➤ {file.name}")
                if len(files) > 3:
                    self.log_organizer(f"   ... and {len(files) - 3} more")
        
        if not preview and total_moved > 0:
            messagebox.showinfo("Success", f"Successfully organized {total_moved} files!")
    
    def get_organize_image_files(self, folder_path):
        files = []
        if self.organize_include_subfolders.get():
            for file_path in folder_path.rglob("*"):
                if file_path.is_file() and file_path.suffix.lower() in self.image_extensions:
                    files.append(file_path)
        else:
            for file_path in folder_path.iterdir():
                if file_path.is_file() and file_path.suffix.lower() in self.image_extensions:
                    files.append(file_path)
        return sorted(files)
    
    def log_organizer(self, message):
        self.organizer_results.insert(tk.END, message + "\n")
        self.organizer_results.see(tk.END)
        self.root.update_idletasks()
    
    def clear_organizer_log(self):
        self.organizer_results.delete(1.0, tk.END)
    
    # ===== BATCH RENAME TAB METHODS =====
    
    def on_rename_method_change(self):
        method = self.rename_method.get()
        
        # Enable/disable controls
        controls = {
            'pattern': self.pattern_entry,
            'start': self.start_entry,
            'digits': self.digits_entry,
            'find': self.find_entry,
            'replace': self.replace_entry,
            'case': self.case_combo
        }
        
        # Disable all first
        for control in controls.values():
            control.config(state="disabled")
        
        # Enable based on method
        if method == "sequential":
            for key in ['pattern', 'start', 'digits']:
                controls[key].config(state="normal")
        elif method == "find_replace":
            controls['find'].config(state="normal")
            controls['replace'].config(state="normal")
        elif method == "case_convert":
            controls['case'].config(state="normal")
    
    def generate_new_name(self, file_path, index):
        method = self.rename_method.get()
        
        if method == "sequential":
            pattern = self.rename_pattern.get()
            start = int(self.rename_start_number.get() or "1")
            digits = int(self.rename_digits.get() or "3")
            number = start + index
            return f"{pattern}{str(number).zfill(digits)}{file_path.suffix}"
            
        elif method == "date_based":
            date = self.get_exif_date(file_path)
            if date:
                return f"{date.strftime('%Y%m%d_%H%M%S')}{file_path.suffix}"
            else:
                mod_time = datetime.fromtimestamp(file_path.stat().st_mtime)
                return f"{mod_time.strftime('%Y%m%d_%H%M%S')}_NoEXIF{file_path.suffix}"
                
        elif method == "find_replace":
            find_text = self.find_text.get()
            replace_text = self.replace_text.get()
            new_stem = file_path.stem.replace(find_text, replace_text)
            return f"{new_stem}{file_path.suffix}"
            
        elif method == "case_convert":
            case_opt = self.case_option.get()
            stem = file_path.stem
            
            if case_opt == "UPPERCASE":
                new_stem = stem.upper()
            elif case_opt == "lowercase":
                new_stem = stem.lower()
            elif case_opt == "Title Case":
                new_stem = stem.title()
            else:
                new_stem = stem
                
            return f"{new_stem}{file_path.suffix}"
        
        return file_path.name
    
    def batch_rename_images(self, preview=False):
        source_path = Path(self.rename_source_dir.get().strip())
        method = self.rename_method.get()
        
        if not source_path.exists():
            messagebox.showerror("Error", "Source folder does not exist.")
            return
        
        # Validation
        if method == "sequential":
            try:
                int(self.rename_start_number.get() or "1")
                int(self.rename_digits.get() or "3")
            except ValueError:
                messagebox.showerror("Error", "Start number and digits must be integers.")
                return
        elif method == "find_replace":
            if not self.find_text.get():
                messagebox.showerror("Error", "Please enter text to find.")
                return
        
        self.rename_results.delete(1.0, tk.END)
        
        files = self.get_rename_image_files(source_path)
        if not files:
            self.log_rename("No image files found.")
            return
        
        mode_text = "PREVIEW MODE" if preview else "APPLYING RENAMES"
        self.log_rename(f"=== {mode_text} ===")
        
        count = 0
        for i, file in enumerate(files):
            try:
                old_name = file.name
                new_name = self.generate_new_name(file, i)
                
                if old_name != new_name:
                    self.log_rename(f"➤ '{old_name}' → '{new_name}'")
                    
                    if not preview:
                        new_path = file.parent / new_name
                        if new_path.exists():
                            self.log_rename(f"   ⚠️ Target exists, skipping")
                            continue
                        file.rename(new_path)
                        count += 1
                        self.log_rename(f"   ✅ Renamed")
                    else:
                        count += 1
                        
            except Exception as e:
                self.log_rename(f"❌ Error renaming {file.name}: {e}")
        
        if not preview and count > 0:
            messagebox.showinfo("Success", f"Successfully renamed {count} files!")
    
    def get_rename_image_files(self, folder_path):
        files = []
        if self.rename_include_subfolders.get():
            for file_path in folder_path.rglob("*"):
                if file_path.is_file() and file_path.suffix.lower() in self.image_extensions:
                    files.append(file_path)
        else:
            for file_path in folder_path.iterdir():
                if file_path.is_file() and file_path.suffix.lower() in self.image_extensions:
                    files.append(file_path)
        return sorted(files)
    
    def log_rename(self, message):
        self.rename_results.insert(tk.END, message + "\n")
        self.rename_results.see(tk.END)
        self.root.update_idletasks()
    
    def clear_rename_log(self):
        self.rename_results.delete(1.0, tk.END)
    
    # ===== CONSOLIDATOR TAB METHODS =====
    
    def get_file_extensions(self, folder_path):
        """Scan the folder and return a dictionary of file extensions and their counts"""
        extension_counts = Counter()
        
        for root, _, files in os.walk(folder_path):
            for file in files:
                _, ext = os.path.splitext(file)
                if ext:  # Only count non-empty extensions
                    ext = ext.lower()  # Convert to lowercase for consistency
                    extension_counts[ext] += 1
        
        return extension_counts
    
    def analyze_extensions(self):
        """Analyze the folder to find all file extensions"""
        folder_path = self.consolidate_folder_path.get().strip()
        
        if not folder_path:
            messagebox.showerror("Error", "Please select a folder first.")
            return
            
        if not os.path.isdir(folder_path):
            messagebox.showerror("Error", "The selected path is not a valid folder.")
            return
        
        # Clear log
        self.delete_results.delete(1.0, tk.END)
        
        try:
            # Get file extensions
            extension_counts = self.get_file_extensions(folder_path)
            
            if not extension_counts:
                self.log_delete("No files found in the folder.")
                messagebox.showinfo("Analysis Result", "No files found in the selected folder.")
                return
            
            # Update the treeview
            self.update_extensions_treeview(extension_counts)
            
            # Log the results
            self.log_delete(f"File Extension Analysis for {folder_path}:")
            for ext, count in sorted(extension_counts.items(), key=lambda x: x[0]):
                self.log_delete(f"{ext}: {count} files")
            
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred during analysis: {str(e)}")
    
    def move_files_from_subfolders(self):
        """Move all files from subfolders to the main folder and remove empty folders"""
        folder_path = self.consolidate_folder_path.get().strip()
        
        if not folder_path:
            messagebox.showerror("Error", "Please select a folder first.")
            return
            
        if not os.path.isdir(folder_path):
            messagebox.showerror("Error", "The selected path is not a valid folder.")
            return
        
        # Confirm
        confirm = messagebox.askyesno(
            "Confirm Operation",
            f"This will move ALL files from ALL subfolders of:\n\n{folder_path}\n\n" +
            "to the main folder and remove the empty subfolders. Continue?"
        )
        
        if not confirm:
            return
        
        # Clear log
        self.consolidate_results.delete(1.0, tk.END)
        
        try:
            # Count statistics
            total_files_moved = 0
            total_folders_removed = 0
            failed_moves = 0
            
            # Keep track of subfolders for later removal
            folders_to_remove = []
            
            # Walk through all subfolders
            for dirpath, dirnames, filenames in os.walk(folder_path, topdown=False):
                # Skip the root folder itself
                if dirpath == folder_path:
                    continue
                
                # Process files in this subfolder
                for filename in filenames:
                    src_path = os.path.join(dirpath, filename)
                    dst_path = os.path.join(folder_path, filename)
                    
                    # Handle file name conflicts by adding a number
                    if os.path.exists(dst_path):
                        name, ext = os.path.splitext(filename)
                        counter = 1
                        while os.path.exists(dst_path):
                            new_filename = f"{name}_{counter}{ext}"
                            dst_path = os.path.join(folder_path, new_filename)
                            counter += 1
                    
                    # Move the file
                    try:
                        shutil.move(src_path, dst_path)
                        total_files_moved += 1
                        self.log_consolidate(f"Moved: {src_path} to {dst_path}")
                    except Exception as e:
                        self.log_consolidate(f"Failed to move {src_path}: {e}")
                        failed_moves += 1
                
                # Add this folder to removal list
                folders_to_remove.append(dirpath)
            
            # Remove empty folders (in reverse order to handle nested folders)
            for folder in folders_to_remove:
                try:
                    os.rmdir(folder)
                    total_folders_removed += 1
                    self.log_consolidate(f"Removed folder: {folder}")
                except Exception as e:
                    self.log_consolidate(f"Failed to remove folder {folder}: {e}")
            
            # Show result
            result_message = f"Operation completed!\n\n"
            result_message += f"Files moved: {total_files_moved}\n"
            result_message += f"Folders removed: {total_folders_removed}\n"
            
            if failed_moves > 0:
                result_message += f"Failed operations: {failed_moves} (see log for details)\n"
            
            messagebox.showinfo("Operation Complete", result_message)
            
            # Auto-analyze after moving
            self.analyze_extensions()
        
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
    
    def move_to_extension_folders_ui(self):
        """UI for moving files to folders based on their extensions"""
        folder_path = self.consolidate_folder_path.get().strip()
        
        if not folder_path:
            messagebox.showerror("Error", "Please select a folder first.")
            return
            
        if not os.path.isdir(folder_path):
            messagebox.showerror("Error", "The selected path is not a valid folder.")
            return
        
        # First analyze to populate extensions
        extension_counts = self.get_file_extensions(folder_path)
        if not extension_counts:
            messagebox.showinfo("No Files", "No files found in the selected folder.")
            return
        
        # Create a dialog to select extensions
        dialog = tk.Toplevel(self.root)
        dialog.title("Select Extensions to Move")
        dialog.geometry("400x500")
        dialog.resizable(True, True)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Dialog content frame
        content_frame = ttk.Frame(dialog, padding="20")
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = ttk.Label(content_frame, text="Select Extensions to Move", font=('Arial', 12, 'bold'))
        title_label.pack(pady=(0, 15))
        
        # Info
        info_label = ttk.Label(content_frame, text="Select the file extensions you want to move to separate folders:")
        info_label.pack(pady=(0, 15))
        
        # Extensions frame with scrollbar
        ext_frame = ttk.Frame(content_frame)
        ext_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Canvas and scrollbar for extensions
        canvas = tk.Canvas(ext_frame)
        scrollbar = ttk.Scrollbar(ext_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Extension checkboxes
        extension_vars = {}
        for ext in sorted(extension_counts.keys()):
            var = tk.BooleanVar(value=False)
            extension_vars[ext] = var
            ttk.Checkbutton(scrollable_frame, text=f"{ext} ({extension_counts[ext]} files)", variable=var).pack(anchor=tk.W, pady=2)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Buttons
        button_frame = ttk.Frame(content_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        def select_all():
            for var in extension_vars.values():
                var.set(True)
        
        def deselect_all():
            for var in extension_vars.values():
                var.set(False)
        
        ttk.Button(button_frame, text="Select All", command=select_all).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Deselect All", command=deselect_all).pack(side=tk.LEFT, padx=5)
        
        def move_selected():
            # Get selected extensions
            extensions_to_move = []
            for ext, var in extension_vars.items():
                if var.get():
                    extensions_to_move.append(ext)
            
            if not extensions_to_move:
                messagebox.showinfo("No Selection", "No file extensions selected for moving to folders.")
                return
            
            dialog.destroy()
            self.move_to_extension_folders(folder_path, extensions_to_move)
        
        ttk.Button(button_frame, text="Move Selected", command=move_selected).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side=tk.RIGHT, padx=5)
        
        # Center dialog
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (dialog.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
    
    def move_to_extension_folders(self, folder_path, extensions_to_move):
        """Move files to folders based on their extensions"""
        # Clear log
        self.consolidate_results.delete(1.0, tk.END)
        
        try:
            # Create folders for selected extensions and move the files into them
            files_moved = 0
            folders_created = 0
            failed_moves = 0
            
            # Create a dictionary to track extension folders
            ext_folders = {}
            
            # First pass: create the extension folders
            for ext in extensions_to_move:
                # Remove the dot from the extension for the folder name
                folder_name = ext[1:] if ext.startswith('.') else ext
                folder_path_ext = os.path.join(folder_path, folder_name)
                
                # Create the folder if it doesn't exist
                if not os.path.exists(folder_path_ext):
                    try:
                        os.makedirs(folder_path_ext)
                        ext_folders[ext] = folder_path_ext
                        folders_created += 1
                        self.log_consolidate(f"Created folder: {folder_path_ext}")
                    except Exception as e:
                        self.log_consolidate(f"Failed to create folder for {ext}: {e}")
                        continue
                else:
                    ext_folders[ext] = folder_path_ext
                    self.log_consolidate(f"Folder already exists: {folder_path_ext}")
            
            # Second pass: move the files to their extension folders
            for filename in os.listdir(folder_path):
                file_path = os.path.join(folder_path, filename)
                
                # Skip if it's a directory
                if os.path.isdir(file_path):
                    continue
                
                # Get the file extension
                _, ext = os.path.splitext(filename)
                ext = ext.lower()  # Convert to lowercase for consistency
                
                # If this extension is selected for moving
                if ext in extensions_to_move and ext in ext_folders:
                    dest_folder = ext_folders[ext]
                    dest_path = os.path.join(dest_folder, filename)
                    
                    # Handle filename conflicts
                    if os.path.exists(dest_path):
                        name, ext_part = os.path.splitext(filename)
                        counter = 1
                        while os.path.exists(dest_path):
                            new_filename = f"{name}_{counter}{ext_part}"
                            dest_path = os.path.join(dest_folder, new_filename)
                            counter += 1
                    
                    # Move the file
                    try:
                        shutil.move(file_path, dest_path)
                        files_moved += 1
                        self.log_consolidate(f"Moved: {file_path} to {dest_path}")
                    except Exception as e:
                        failed_moves += 1
                        self.log_consolidate(f"Failed to move {file_path}: {e}")
            
            # Show result
            result_message = f"Organization completed!\n\n"
            result_message += f"Folders created: {folders_created}\n"
            result_message += f"Files moved: {files_moved}\n"
            
            if failed_moves > 0:
                result_message += f"Failed moves: {failed_moves} (see log for details)\n"
            
            messagebox.showinfo("Operation Complete", result_message)
            
            # Re-analyze after moving
            self.analyze_extensions()
        
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
    
    def delete_selected_extensions(self):
        """Delete files with selected extensions"""
        folder_path = self.consolidate_folder_path.get().strip()
        
        # Get selected extensions
        extensions_to_delete = []
        for ext, var in self.extension_vars.items():
            if var.get():
                extensions_to_delete.append(ext)
        
        if not extensions_to_delete:
            messagebox.showinfo("No Selection", "No file extensions selected for deletion.")
            return
        
        # Confirm
        extensions_str = ", ".join(extensions_to_delete)
        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"WARNING: This will permanently delete ALL files with these extensions:\n\n{extensions_str}\n\n" +
            f"from the folder: {folder_path}\n\n" +
            "This cannot be undone. Continue?"
        )
        
        if not confirm:
            return
        
        # Double check with a typed confirmation
        confirm_text = "DELETE"
        confirm_input = tk.simpledialog.askstring(
            "Type to confirm",
            f"To confirm deletion, type '{confirm_text}' in the box below:",
            parent=self.root
        )
        
        if confirm_input != confirm_text:
            messagebox.showinfo("Cancelled", "Deletion cancelled.")
            return
        
        # Clear log
        self.delete_results.delete(1.0, tk.END)
        
        try:
            # Delete files with specific extensions from the folder
            files_deleted = 0
            failed_deletes = 0
            
            for filename in os.listdir(folder_path):
                file_path = os.path.join(folder_path, filename)
                
                # Skip if it's a directory
                if os.path.isdir(file_path):
                    continue
                
                # Check file extension
                _, ext = os.path.splitext(filename)
                ext = ext.lower()  # Convert to lowercase for consistency
                
                if ext in extensions_to_delete:
                    try:
                        os.remove(file_path)
                        files_deleted += 1
                        self.log_delete(f"Deleted: {file_path}")
                    except Exception as e:
                        failed_deletes += 1
                        self.log_delete(f"Failed to delete {file_path}: {e}")
            
            # Show result
            result_message = f"Deletion completed!\n\n"
            result_message += f"Files deleted: {files_deleted}\n"
            
            if failed_deletes > 0:
                result_message += f"Failed deletions: {failed_deletes} (see log for details)\n"
            
            messagebox.showinfo("Operation Complete", result_message)
            
            # Re-analyze after deletion
            self.analyze_extensions()
        
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
    
    def convert_webp_to_jpg(self):
        """Convert WebP images to JPG format"""
        folder_path = self.consolidate_folder_path.get().strip()
        
        if not folder_path:
            messagebox.showerror("Error", "Please select a folder first.")
            return
            
        if not os.path.isdir(folder_path):
            messagebox.showerror("Error", "The selected path is not a valid folder.")
            return
        
        if not PIL_AVAILABLE:
            messagebox.showerror("Error", "PIL/Pillow is not installed. Please install it to use WebP conversion:\n\npip install Pillow")
            return
        
        # Clear log
        self.webp_results.delete(1.0, tk.END)
        
        try:
            # Get conversion options
            quality = int(self.webp_quality.get())
            recursively = self.webp_recursive.get()
            delete_originals = self.webp_delete_originals.get()
            
            # Find all webp files in the specified folder
            webp_files = []
            if recursively:
                for root, _, files in os.walk(folder_path):
                    for filename in files:
                        if filename.lower().endswith('.webp'):
                            webp_files.append(os.path.join(root, filename))
            else:
                for filename in os.listdir(folder_path):
                    file_path = os.path.join(folder_path, filename)
                    if not os.path.isdir(file_path) and filename.lower().endswith('.webp'):
                        webp_files.append(file_path)
            
            if not webp_files:
                self.log_webp("No WebP images found in the selected folder.")
                messagebox.showinfo("No Files", "No WebP images found in the selected folder.")
                return
            
            # Process each WebP file
            files_converted = 0
            failed_conversions = 0
            
            for webp_path in webp_files:
                try:
                    # Create output filename (same path but with .jpg extension)
                    base_name = os.path.splitext(webp_path)[0]
                    jpg_path = base_name + '.jpg'
                    
                    # Handle name conflict
                    if os.path.exists(jpg_path):
                        counter = 1
                        while os.path.exists(jpg_path):
                            jpg_path = f"{base_name}_{counter}.jpg"
                            counter += 1
                    
                    # Open and convert the image
                    with Image.open(webp_path) as img:
                        # Convert to RGB mode since JPG doesn't support transparency
                        if img.mode in ('RGBA', 'LA') or (img.mode == 'P' and 'transparency' in img.info):
                            # Create white background
                            background = Image.new('RGB', img.size, (255, 255, 255))
                            # Paste the image with transparency on the background
                            if img.mode == 'P':
                                img = img.convert('RGBA')
                            background.paste(img, mask=img.split()[3] if img.mode == 'RGBA' else None)
                            background.save(jpg_path, 'JPEG', quality=quality)
                        else:
                            img.convert('RGB').save(jpg_path, 'JPEG', quality=quality)
                    
                    self.log_webp(f"Converted: {webp_path} to {jpg_path}")
                    files_converted += 1
                    
                    # Delete the original if requested
                    if delete_originals:
                        os.remove(webp_path)
                        self.log_webp(f"Deleted original: {webp_path}")
                        
                except Exception as e:
                    failed_conversions += 1
                    self.log_webp(f"Failed to convert {webp_path}: {e}")
            
            # Show result
            if files_converted == 0 and failed_conversions == 0:
                result_message = "No WebP images found in the selected folder."
            else:
                result_message = f"Conversion completed!\n\n"
                result_message += f"Images converted: {files_converted}\n"
                
                if failed_conversions > 0:
                    result_message += f"Failed conversions: {failed_conversions} (see log for details)\n"
            
            messagebox.showinfo("Conversion Complete", result_message)
            
            # Re-analyze after conversion
            self.analyze_extensions()
        
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
    
    def detect_faces(self):
        """Detect faces in images and copy them to a 'faces' folder"""
        if not OPENCV_AVAILABLE:
            messagebox.showerror("Error", "OpenCV is not available. Please install OpenCV to use face detection:\n\npip install opencv-python")
            return
        
        folder_path = self.face_folder_path.get().strip()
        
        if not folder_path:
            messagebox.showerror("Error", "Please select a folder first.")
            return
            
        if not os.path.isdir(folder_path):
            messagebox.showerror("Error", "The selected path is not a valid folder.")
            return
        
        # Clear log
        self.face_results.delete(1.0, tk.END)
        
        try:
            # Get detection options
            recursively = self.face_recursive.get()
            min_size = int(float(self.face_min_size.get()))
            confidence = float(self.face_confidence.get())
            create_face_folder = self.face_create_folder.get()
            
            # Load the pre-trained face detection model
            try:
                face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
                if face_cascade.empty():
                    self.log_face("Error: Face cascade model could not be loaded.")
                    return
            except Exception as e:
                self.log_face(f"Error loading face detection model: {e}")
                return
            
            # Create faces folder if requested
            faces_folder = None
            if create_face_folder:
                faces_folder = os.path.join(folder_path, "faces")
                if not os.path.exists(faces_folder):
                    os.makedirs(faces_folder)
                    self.log_face(f"Created folder for images with faces: {faces_folder}")
            
            # Counters
            processed_count = 0
            images_with_faces = 0
            total_faces = 0
            
            # Get all image files in the specified folder
            image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp']
            image_files = []
            
            if recursively:
                for root, _, files in os.walk(folder_path):
                    for filename in files:
                        ext = os.path.splitext(filename.lower())[1]
                        if ext in image_extensions:
                            image_files.append(os.path.join(root, filename))
            else:
                for filename in os.listdir(folder_path):
                    file_path = os.path.join(folder_path, filename)
                    if not os.path.isdir(file_path):
                        ext = os.path.splitext(filename.lower())[1]
                        if ext in image_extensions:
                            image_files.append(file_path)
            
            if not image_files:
                self.log_face("No image files found in the selected folder.")
                messagebox.showinfo("No Files", "No image files found in the selected folder.")
                return
            
            # Process each image file
            for img_path in image_files:
                try:
                    # Read the image with OpenCV
                    img = cv2.imread(img_path)
                    if img is None:
                        self.log_face(f"Could not read image: {img_path}")
                        continue
                    
                    # Convert to grayscale for face detection
                    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                    
                    # Detect faces
                    faces = face_cascade.detectMultiScale(
                        gray,
                        scaleFactor=1.1,
                        minNeighbors=5,
                        minSize=(min_size, min_size),
                        flags=cv2.CASCADE_SCALE_IMAGE
                    )
                    
                    processed_count += 1
                    
                    # If faces were detected
                    if len(faces) > 0:
                        images_with_faces += 1
                        total_faces += len(faces)
                        self.log_face(f"Found {len(faces)} face(s) in {img_path}")
                        
                        # Copy to faces folder if requested
                        if create_face_folder and faces_folder:
                            dest_path = os.path.join(faces_folder, os.path.basename(img_path))
                            
                            # Handle filename conflicts
                            if os.path.exists(dest_path):
                                base_name, ext = os.path.splitext(os.path.basename(img_path))
                                counter = 1
                                while os.path.exists(dest_path):
                                    new_filename = f"{base_name}_faces_{counter}{ext}"
                                    dest_path = os.path.join(faces_folder, new_filename)
                                    counter += 1
                    
                            # Copy the image
                            shutil.copy2(img_path, dest_path)
                            self.log_face(f"Copied to: {dest_path}")
                            
                            # Optionally, draw rectangles around faces and save marked image
                            marked_img = img.copy()
                            for (x, y, w, h) in faces:
                                cv2.rectangle(marked_img, (x, y), (x+w, y+h), (0, 255, 0), 2)
                            
                            # Save the marked image
                            base_name, ext = os.path.splitext(os.path.basename(img_path))
                            marked_path = os.path.join(faces_folder, f"{base_name}_marked{ext}")
                            cv2.imwrite(marked_path, marked_img)
                            self.log_face(f"Saved marked image: {marked_path}")
                
                except Exception as e:
                    self.log_face(f"Error processing {img_path}: {e}")
            
            # Show result
            if processed_count == 0:
                result_message = "No image files found in the selected folder."
                if not recursively:
                    result_message += "\nTry enabling the 'Process subfolders recursively' option."
            else:
                result_message = f"Face detection completed!\n\n"
                result_message += f"Images processed: {processed_count}\n"
                result_message += f"Images with faces: {images_with_faces}\n"
                result_message += f"Total faces detected: {total_faces}\n"
                
                if create_face_folder and images_with_faces > 0:
                    faces_folder = os.path.join(folder_path, "faces")
                    result_message += f"\nImages with faces copied to:\n{faces_folder}"
            
            messagebox.showinfo("Face Detection Complete", result_message)
        
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
    
    def log_consolidate(self, message):
import os
import sys
import tkinter as tk
from tkinter import ttk, filedialog

class UnifiedMediaManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Unified Media Manager")
        self.root.geometry("800x600")
        self.root.resizable(True, True)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self.consolidate_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.consolidate_tab, text="Consolidate")

        self.consolidate_folder_path = tk.StringVar()
        self.consolidate_folder_path_label = ttk.Label(self.consolidate_tab, text="Folder Path:")
        self.consolidate_folder_path_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.consolidate_folder_path_entry = ttk.Entry(self.consolidate_tab, textvariable=self.consolidate_folder_path, width=50)
        self.consolidate_folder_path_entry.grid(row=0, column=1, padx=10, pady=10)
        self.consolidate_folder_path_button = ttk.Button(self.consolidate_tab, text="Browse", command=self.browse_consolidate_folder)
        self.consolidate_folder_path_button.grid(row=0, column=2, padx=10, pady=10)

        self.consolidate_results = tk.Text(self.consolidate_tab, height=20, width=80)
        self.consolidate_results.grid(row=1, column=0, columnspan=3, padx=10, pady=10)

        self.delete_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.delete_tab, text="Delete")

        self.source_dir = tk.StringVar()
        self.source_dir_label = ttk.Label(self.delete_tab, text="Source Directory:")
        self.source_dir_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.source_dir_entry = ttk.Entry(self.delete_tab, textvariable=self.source_dir, width=50)
        self.source_dir_entry.grid(row=0, column=1, padx=10, pady=10)
        self.source_dir_button = ttk.Button(self.delete_tab, text="Browse", command=self.browse_source_dir)
        self.source_dir_button.grid(row=0, column=2, padx=10, pady=10)

        self.delete_results = tk.Text(self.delete_tab, height=20, width=80)
        self.delete_results.grid(row=1, column=0, columnspan=3, padx=10, pady=10)

        self.webp_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.webp_tab, text="WebP")

        self.folder_path = tk.StringVar()
        self.folder_path_label = ttk.Label(self.webp_tab, text="Folder Path:")
        self.folder_path_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.folder_path_entry = ttk.Entry(self.webp_tab, textvariable=self.folder_path, width=50)
        self.folder_path_entry.grid(row=0, column=1, padx=10, pady=10)
        self.folder_path_button = ttk.Button(self.webp_tab, text="Browse", command=self.browse_folder)
        self.folder_path_button.grid(row=0, column=2, padx=10, pady=10)

        self.webp_results = tk.Text(self.webp_tab, height=20, width=80)
        self.webp_results.grid(row=1, column=0, columnspan=3, padx=10, pady=10)

        self.face_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.face_tab, text="Face")

        self.organize_source_dir = tk.StringVar()
        self.organize_source_dir_label = ttk.Label(self.face_tab, text="Organize Source Directory:")
        self.organize_source_dir_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.organize_source_dir_entry = ttk.Entry(self.face_tab, textvariable=self.organize_source_dir, width=50)
        self.organize_source_dir_entry.grid(row=0, column=1, padx=10, pady=10)
        self.organize_source_dir_button = ttk.Button(self.face_tab, text="Browse", command=self.browse_organize_source_dir)
        self.organize_source_dir_button.grid(row=0, column=2, padx=10, pady=10)

        self.rename_source_dir = tk.StringVar()
        self.rename_source_dir_label = ttk.Label(self.face_tab, text="Rename Source Directory:")
        self.rename_source_dir_label.grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.rename_source_dir_entry = ttk.Entry(self.face_tab, textvariable=self.rename_source_dir, width=50)
        self.rename_source_dir_entry.grid(row=1, column=1, padx=10, pady=10)
        self.rename_source_dir_button = ttk.Button(self.face_tab, text="Browse", command=self.browse_rename_source_dir)
        self.rename_source_dir_button.grid(row=1, column=2, padx=10, pady=10)

        self.face_folder_path = tk.StringVar()
        self.face_folder_path_label = ttk.Label(self.face_tab, text="Face Folder Path:")
        self.face_folder_path_label.grid(row=2, column=0, padx=10, pady=10, sticky="w")
        self.face_folder_path_entry = ttk.Entry(self.face_tab, textvariable=self.face_folder_path, width=50)
        self.face_folder_path_entry.grid(row=2, column=1, padx=10, pady=10)
        self.face_folder_path_button = ttk.Button(self.face_tab, text="Browse", command=self.browse_face_folder)
        self.face_folder_path_button.grid(row=2, column=2, padx=10, pady=10)

        self.face_results = tk.Text(self.face_tab, height=20, width=80)
        self.face_results.grid(row=3, column=0, columnspan=3, padx=10, pady=10)

    def browse_consolidate_folder(self):
        folder_path = filedialog.askdirectory()
        if folder_path:
            self.consolidate_folder_path.set(folder_path)

    def browse_source_dir(self):
        folder_path = filedialog.askdirectory()
        if folder_path:
            self.source_dir.set(folder_path)

    def browse_folder(self):
        folder_path = filedialog.askdirectory()
        if folder_path:
            self.folder_path.set(folder_path)

    def browse_organize_source_dir(self):
        folder_path = filedialog.askdirectory()
        if folder_path:
            self.organize_source_dir.set(folder_path)

    def browse_rename_source_dir(self):
        folder_path = filedialog.askdirectory()
        if folder_path:
            self.rename_source_dir.set(folder_path)

    def browse_face_folder(self):
        folder_path = filedialog.askdirectory()
        if folder_path:
            self.face_folder_path.set(folder_path)

    def log_consolidate(self, message):
        self.consolidate_results.insert(tk.END, message + "\n")
        self.consolidate_results.see(tk.END)
        self.root.update_idletasks()
    
    def log_delete(self, message):
        self.delete_results.insert(tk.END, message + "\n")
        self.delete_results.see(tk.END)
        self.root.update_idletasks()
    
    def log_webp(self, message):
        self.webp_results.insert(tk.END, message + "\n")
        self.webp_results.see(tk.END)
        self.root.update_idletasks()
    
    def log_face(self, message):
        self.face_results.insert(tk.END, message + "\n")
        self.face_results.see(tk.END)
        self.root.update_idletasks()

def main():
    root = tk.Tk()
    app = UnifiedMediaManager(root)
    
    # If running from command line with a path, auto-start analysis
    if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]):
        # Set the folder path for all relevant tabs
        folder_path = sys.argv[1]
        app.consolidate_folder_path.set(folder_path)
        app.source_dir.set(folder_path)
        app.folder_path.set(folder_path)
        app.organize_source_dir.set(folder_path)
        app.rename_source_dir.set(folder_path)
        app.face_folder_path.set(folder_path)
        
        # Auto-analyze extensions for the deletion tab (like the standalone version)
        # This mimics the behavior of the media consolidator when run with a path argument
        root.after(500, app.analyze_extensions)
    
    root.mainloop()

if __name__ == "__main__":
    main()
