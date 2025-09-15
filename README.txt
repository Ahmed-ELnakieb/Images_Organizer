# Images Organizer - Unified Media Management Tool

This tool helps you manage your media files with a comprehensive set of features in one easy-to-use application.

## How to Use

### Quick Start
1. **Double-click on "launch_unified.bat"** 
2. The unified media management tool will start
3. Use the tabbed interface to access all features

### Features Overview

#### Collect & Consolidate
- Move files from subfolders to main folder
- Collect scattered images into one location
- Move files to extension-based folders

#### Organize & Sort
- Sort images by Date Taken (EXIF)
- Organize by Dimensions (Landscape/Portrait/Square)
- Group by File Size ranges
- Sort by Creation/Modified Date
- Delete files by extension

#### Rename & Modify
- Sequential Numbering (IMG_001, IMG_002, etc.)
- Date-based Naming from EXIF or file dates
- Find & Replace text in filenames
- Case Conversion (UPPERCASE, lowercase, Title Case)
- Remove or replace prefixes in filenames
- Convert WebP images to JPG format

#### Advanced Tools
- Detect faces in images (with OpenCV)

## Requirements
- Python 3.6 or later
- Windows operating system
- Optional dependencies:
  - Pillow library (for WebP to JPG conversion and EXIF features) - Install with: pip install Pillow
  - OpenCV library (for face detection) - Install with: pip install opencv-python

## Tips
- Always preview operations before applying them
- Logs are saved in the "logs" folder
- Keep backups of important files before bulk operations
- The application automatically handles file name conflicts

## Legacy Applications

This repository also contains the original separate applications:
- Unified Image Manager (unified_image_manager.py)
- Media File Consolidator (move_all_media.py)

These can be launched with their respective batch files but are superseded by the unified tool.

Created by: ELnakieb (ahmedelnakieb95@gmail.com)