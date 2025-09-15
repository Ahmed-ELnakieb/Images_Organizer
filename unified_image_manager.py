#!/usr/bin/env python3
"""
Unified Image Management Tool - Complete Version
Combines image collection, prefix management, image organization, and batch rename functionality.

Developed & Designed by: ELnakieb
Contact: ahmedelnakieb95@gmail.com
"""

import os
import shutil
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from pathlib import Path
import logging
from datetime import datetime
import re

# Optional PIL support for EXIF data
try:
    from PIL import Image, ExifTags
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("Note: PIL/Pillow not installed. EXIF-based features will use fallback methods.")

class UnifiedImageManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Unified Image Management Tool")
        self.root.geometry("900x750")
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
        
    def setup_logging(self):
        """Setup logging"""
        log_dir = Path(__file__).parent / "logs"
        log_dir.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = log_dir / f"unified_log_{timestamp}.txt"
        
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
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Unified Image Management Tool", 
                               font=('Arial', 18, 'bold'))
        title_label.grid(row=0, column=0, pady=(0, 5))
        
        # Credits
        credits_label = ttk.Label(main_frame, text="Developed & Designed by ELnakieb | ahmedelnakieb95@gmail.com", 
                                 font=('Arial', 9, 'italic'), foreground='gray')
        credits_label.grid(row=1, column=0, pady=(0, 15))
        
        # Notebook
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Setup all tabs
        self.setup_collection_tab()
        self.setup_prefix_tab()
        self.setup_organizer_tab()
        self.setup_batch_rename_tab()
        
    def setup_collection_tab(self):
        """Collection tab"""
        frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(frame, text="📂 Collect Images")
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
        
    def setup_prefix_tab(self):
        """Prefix management tab"""
        frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(frame, text="🏷️ Manage Prefixes")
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
        
    def setup_organizer_tab(self):
        """Image organizer tab"""
        frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(frame, text="📊 Organize Images")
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
        
    def setup_batch_rename_tab(self):
        """Batch rename tab"""
        frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(frame, text="📝 Batch Rename")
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
    
    # ===== COLLECTION TAB METHODS =====
    
    def browse_source_folder(self):
        folder = filedialog.askdirectory(title="Select source folder")
        if folder:
            self.source_dir.set(folder)
    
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
    
    def browse_folder(self):
        folder = filedialog.askdirectory(title="Select folder containing images")
        if folder:
            self.folder_path.set(folder)
    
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
    
    def browse_organize_folder(self):
        folder = filedialog.askdirectory(title="Select folder to organize")
        if folder:
            self.organize_source_dir.set(folder)
    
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
    
    def browse_rename_folder(self):
        folder = filedialog.askdirectory(title="Select folder for batch rename")
        if folder:
            self.rename_source_dir.set(folder)
    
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

def main():
    root = tk.Tk()
    app = UnifiedImageManager(root)
    root.mainloop()

if __name__ == "__main__":
    main()
