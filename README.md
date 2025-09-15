# Images Organizer - Unified Media Management Tool

**Developed & Designed by ELnakieb**  
📧 Contact: ahmedelnakieb95@gmail.com

## Important Update - Unified Application

This repository now contains a **unified media management tool** that combines all features from both original applications into a single, modern interface.

### 🚀 Quick Start - Use This File to Launch the Application:
**Double-click `launch_unified.bat` to start the Unified Media Management Tool**

## New Unified Media Management Tool Features

The new unified application combines all the functionality of both original tools:

### 📂 Collect & Consolidate
- Move files from subfolders to main folder
- Collect scattered images from folders
- Move files to extension-based folders

### 📊 Organize & Sort
- Sort images by Date Taken, Dimensions, File Size, or Creation Date
- Delete files by extension

### 📝 Rename & Modify
- Sequential numbering
- Date-based naming
- Find and replace text
- Case conversion
- Prefix management
- Convert WebP to JPG

### 🔬 Advanced Tools
- Face detection (with OpenCV)

## Original Applications (Legacy)

These applications are still available but are superseded by the unified tool:

1. **Unified Image Manager** (`unified_image_manager.py`) - Image organization tools
2. **Media File Consolidator** (`move_all_media.py`) - File consolidation tools

## Requirements

- Python 3.6+
- tkinter (included with Python)
- Optional dependencies:
  - Pillow (for EXIF data and WebP conversion) - Install with: `pip install Pillow`
  - OpenCV (for face detection) - Install with: `pip install opencv-python`

## File Structure

```
Images_Organizer/
├── unified_media_manager.py     # NEW: Main unified application
├── launch_unified.bat           # NEW: Main launcher (USE THIS ONE)
├── README.md                    # This file
├── logs/                        # Operation logs (auto-created)
├── unified_image_manager.py     # Original Unified Image Manager (legacy)
├── move_all_media.py            # Original Media File Consolidator (legacy)
├── media_app_launcher.py        # Launcher for Media File Consolidator (legacy)
├── run_media_consolidator.bat   # Launcher for Media File Consolidator (legacy)
└── run_media_consolidator_with_opencv.bat  # Launcher for Media File Consolidator with OpenCV (legacy)
```

## How to Use

### For the New Unified Tool (Recommended)
1. **Double-click `launch_unified.bat`** to start the application
2. Use the tabbed interface to access all features:
   - Home: Overview of all tools
   - Collect & Consolidate: File movement features
   - Organize & Sort: Image organization features
   - Rename & Modify: Name changing features
   - Advanced Tools: Face detection and other advanced features

### For Original Applications (Legacy)
- **Unified Image Manager**: Double-click `launch_unified.bat` (original version)
- **Media File Consolidator**: Double-click `run_media_consolidator.bat` or `run_media_consolidator_with_opencv.bat`

## Tips

- **Always preview first** before running operations
- **Logs are saved** in the `logs/` folder for reference
- **Keep backups** of important files before bulk operations
- **Install Pillow** for EXIF-based features and WebP conversion
- **Install OpenCV** for face detection features

Ready to organize your media? Just double-click `launch_unified.bat` and get started!