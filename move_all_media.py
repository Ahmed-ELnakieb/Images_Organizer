import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import sys
from collections import Counter
from PIL import Image
import io

# Import OpenCV if available, otherwise it will be handled by the launcher
try:
    import cv2
    OPENCV_AVAILABLE = True
except ImportError:
    OPENCV_AVAILABLE = False

def get_file_extensions(folder_path):
    """Scan the folder and return a dictionary of file extensions and their counts"""
    extension_counts = Counter()
    
    for root, _, files in os.walk(folder_path):
        for file in files:
            _, ext = os.path.splitext(file)
            if ext:  # Only count non-empty extensions
                ext = ext.lower()  # Convert to lowercase for consistency
                extension_counts[ext] += 1
    
    return extension_counts

def move_files_and_remove_folders(root_folder):
    """Move all files from subfolders to the root folder and remove empty folders"""
    # Count statistics
    total_files_moved = 0
    total_folders_removed = 0
    failed_moves = 0
    
    # Keep track of subfolders for later removal
    folders_to_remove = []
    
    # Walk through all subfolders
    for dirpath, dirnames, filenames in os.walk(root_folder, topdown=False):
        # Skip the root folder itself
        if dirpath == root_folder:
            continue
        
        # Process files in this subfolder
        for filename in filenames:
            src_path = os.path.join(dirpath, filename)
            dst_path = os.path.join(root_folder, filename)
            
            # Handle file name conflicts by adding a number
            if os.path.exists(dst_path):
                name, ext = os.path.splitext(filename)
                counter = 1
                while os.path.exists(dst_path):
                    new_filename = f"{name}_{counter}{ext}"
                    dst_path = os.path.join(root_folder, new_filename)
                    counter += 1
            
            # Move the file
            try:
                shutil.move(src_path, dst_path)
                total_files_moved += 1
                print(f"Moved: {src_path} to {dst_path}")
            except Exception as e:
                print(f"Failed to move {src_path}: {e}")
                failed_moves += 1
        
        # Add this folder to removal list
        folders_to_remove.append(dirpath)
    
    # Remove empty folders (in reverse order to handle nested folders)
    for folder in folders_to_remove:
        try:
            os.rmdir(folder)
            total_folders_removed += 1
            print(f"Removed folder: {folder}")
        except Exception as e:
            print(f"Failed to remove folder {folder}: {e}")
    
    return total_files_moved, total_folders_removed, failed_moves

def delete_files_by_extension(folder_path, extensions_to_delete):
    """Delete files with specific extensions from the folder"""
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
                print(f"Deleted: {file_path}")
            except Exception as e:
                failed_deletes += 1
                print(f"Failed to delete {file_path}: {e}")
    
    return files_deleted, failed_deletes

def detect_faces_in_images(folder_path, recursively=False, min_size=30, confidence_threshold=0.5, create_face_folder=True):
    """Detect faces in images using OpenCV and move/copy images with faces to a separate folder
    
    Args:
        folder_path: Path to the folder containing images
        recursively: If True, process all subfolders too
        min_size: Minimum face size to detect (in pixels)
        confidence_threshold: Confidence threshold for face detection (0.0-1.0)
        create_face_folder: If True, create 'faces' subfolder and copy images there
    
    Returns:
        Tuple of (processed images count, images with faces count, total faces detected)
    """
    if not OPENCV_AVAILABLE:
        print("OpenCV is not available. Face detection cannot be performed.")
        return 0, 0, 0
    
    # Load the pre-trained face detection model
    try:
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        if face_cascade.empty():
            print("Error: Face cascade model could not be loaded.")
            return 0, 0, 0
    except Exception as e:
        print(f"Error loading face detection model: {e}")
        return 0, 0, 0
    
    # Create faces folder if requested
    faces_folder = None
    if create_face_folder:
        faces_folder = os.path.join(folder_path, "faces")
        if not os.path.exists(faces_folder):
            os.makedirs(faces_folder)
            print(f"Created folder for images with faces: {faces_folder}")
    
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
    
    # Process each image file
    for img_path in image_files:
        try:
            # Read the image with OpenCV
            img = cv2.imread(img_path)
            if img is None:
                print(f"Could not read image: {img_path}")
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
                print(f"Found {len(faces)} face(s) in {img_path}")
                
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
                    print(f"Copied to: {dest_path}")
                    
                    # Optionally, draw rectangles around faces and save marked image
                    marked_img = img.copy()
                    for (x, y, w, h) in faces:
                        cv2.rectangle(marked_img, (x, y), (x+w, y+h), (0, 255, 0), 2)
                    
                    # Save the marked image
                    base_name, ext = os.path.splitext(os.path.basename(img_path))
                    marked_path = os.path.join(faces_folder, f"{base_name}_marked{ext}")
                    cv2.imwrite(marked_path, marked_img)
                    print(f"Saved marked image: {marked_path}")
        
        except Exception as e:
            print(f"Error processing {img_path}: {e}")
    
    return processed_count, images_with_faces, total_faces

def convert_webp_to_jpg(folder_path, delete_originals=False, quality=90, recursively=False):
    """Convert all WebP images to JPG format
    
    Args:
        folder_path: Path to the folder containing WebP images
        delete_originals: Whether to delete original WebP files after conversion
        quality: JPG output quality (1-100)
        recursively: If True, process all subfolders too
    
    Returns:
        Tuple of (converted files count, failed conversions count)
    """
    files_converted = 0
    failed_conversions = 0
    webp_files = []
    
    # Find all webp files in the specified folder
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
    
    # Process each WebP file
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
            
            print(f"Converted: {webp_path} to {jpg_path}")
            files_converted += 1
            
            # Delete the original if requested
            if delete_originals:
                os.remove(webp_path)
                print(f"Deleted original: {webp_path}")
                
        except Exception as e:
            failed_conversions += 1
            print(f"Failed to convert {webp_path}: {e}")
    
    return files_converted, failed_conversions

def move_files_to_extension_folders(folder_path, extensions_to_move):
    """Create folders for selected extensions and move the files into them"""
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
                print(f"Created folder: {folder_path_ext}")
            except Exception as e:
                print(f"Failed to create folder for {ext}: {e}")
                continue
        else:
            ext_folders[ext] = folder_path_ext
            print(f"Folder already exists: {folder_path_ext}")
    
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
                print(f"Moved: {file_path} to {dest_path}")
            except Exception as e:
                failed_moves += 1
                print(f"Failed to move {file_path}: {e}")
    
    return files_moved, folders_created, failed_moves

# GUI Application
class MediaMoverApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Media File Consolidator")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # Set the icon (Windows only)
        try:
            self.root.iconbitmap(default="folder.ico")
        except:
            pass
        
        # Main frame
        main_frame = tk.Frame(root, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = tk.Label(main_frame, text="Media File Consolidator", font=("Arial", 16, "bold"))
        title_label.pack(pady=(0, 20))
        
        # Description
        desc_text = "This tool moves all media files from subfolders into the main folder, removes empty folders, and optionally deletes files by extension."
        desc_label = tk.Label(main_frame, text=desc_text, wraplength=700)
        desc_label.pack(pady=(0, 20))
        
        # Folder selection
        folder_frame = tk.Frame(main_frame)
        folder_frame.pack(fill=tk.X, pady=10)
        
        self.folder_var = tk.StringVar()
        
        folder_label = tk.Label(folder_frame, text="Folder:", width=10)
        folder_label.pack(side=tk.LEFT, padx=(0, 10))
        
        folder_entry = tk.Entry(folder_frame, textvariable=self.folder_var, width=50)
        folder_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        browse_button = tk.Button(folder_frame, text="Browse", command=self.browse_folder)
        browse_button.pack(side=tk.LEFT, padx=(10, 0))
        
        # Analyze button
        self.analyze_button = tk.Button(main_frame, text="Analyze Extensions", command=self.analyze_folder, bg="#2196F3", fg="white", font=("Arial", 11))
        self.analyze_button.pack(pady=10)
        
        # Extensions frame
        self.extensions_frame = tk.LabelFrame(main_frame, text="File Extensions", padx=10, pady=10)
        self.extensions_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Create extensions treeview
        self.create_extensions_treeview()
        
        # Action buttons frame
        action_frame = tk.Frame(main_frame)
        action_frame.pack(fill=tk.X, pady=10)
        
        # Process button
        self.process_button = tk.Button(action_frame, text="Move Files", command=self.process_folder, 
                                        bg="#4CAF50", fg="white", font=("Arial", 12))
        self.process_button.pack(side=tk.LEFT, padx=5)
        
        # Move to extension folders button
        self.ext_folders_button = tk.Button(action_frame, text="Move to Extension Folders", 
                                           command=self.move_to_extension_folders,
                                           bg="#2196F3", fg="white", font=("Arial", 12))
        self.ext_folders_button.pack(side=tk.LEFT, padx=5)
        self.ext_folders_button.config(state=tk.DISABLED)  # Disabled until analysis is done
        
        # WebP to JPG conversion button
        self.convert_webp_button = tk.Button(action_frame, text="Convert WebP to JPG", 
                                          command=self.convert_webp_images,
                                          bg="#9C27B0", fg="white", font=("Arial", 12))
        self.convert_webp_button.pack(side=tk.LEFT, padx=5)
        
        # Face detection button (only if OpenCV is available)
        if OPENCV_AVAILABLE:
            self.detect_faces_button = tk.Button(action_frame, text="Detect Faces", 
                                              command=self.detect_faces,
                                              bg="#FF9800", fg="white", font=("Arial", 12))
            self.detect_faces_button.pack(side=tk.LEFT, padx=5)
        
        # Delete selected extensions button
        self.delete_button = tk.Button(action_frame, text="Delete Selected Extensions", command=self.delete_selected_extensions,
                                       bg="#F44336", fg="white", font=("Arial", 12))
        self.delete_button.pack(side=tk.LEFT, padx=5)
        self.delete_button.config(state=tk.DISABLED)  # Disabled until analysis is done
        
        # Status
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_label = tk.Label(main_frame, textvariable=self.status_var, wraplength=700)
        status_label.pack(pady=5)
        
        # Log
        log_frame = tk.Frame(main_frame)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        log_label = tk.Label(log_frame, text="Log:")
        log_label.pack(anchor=tk.W)
        
        self.log_text = tk.Text(log_frame, height=8, width=70)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Set scrollbar
        scrollbar = tk.Scrollbar(self.log_text)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.log_text.yview)
        
        # If path is provided as command line argument
        if len(sys.argv) > 1:
            path = sys.argv[1]
            if os.path.isdir(path):
                self.folder_var.set(path)
                # Auto-analyze if run with a path argument
                self.root.after(500, self.analyze_folder)
    
    def create_extensions_treeview(self):
        """Create the treeview for displaying file extensions"""
        # Frame for treeview and scrollbar
        tree_frame = tk.Frame(self.extensions_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create treeview with columns
        self.extensions_tree = ttk.Treeview(tree_frame, columns=("Extension", "Count", "Delete"), show="headings", selectmode="extended")
        
        # Define columns
        self.extensions_tree.heading("Extension", text="Extension")
        self.extensions_tree.heading("Count", text="Count")
        self.extensions_tree.heading("Delete", text="Delete")
        
        self.extensions_tree.column("Extension", width=150)
        self.extensions_tree.column("Count", width=100)
        self.extensions_tree.column("Delete", width=100)
        
        # Add scrollbar
        tree_scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.extensions_tree.yview)
        self.extensions_tree.configure(yscrollcommand=tree_scrollbar.set)
        
        # Pack treeview and scrollbar
        self.extensions_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Add checkbox handling
        self.extension_vars = {}  # Dictionary to store checkbox variables
    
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
            
            # Insert the item with checkbox
            item_id = self.extensions_tree.insert("", "end", values=(ext, count, ""))
            
            # Create a checkbutton in the "Delete" column
            self.extensions_tree.item(item_id, tags=(item_id,))
            
            # Create and place the checkbutton
            checkbutton = ttk.Checkbutton(self.extensions_tree, variable=var, onvalue=True, offvalue=False)
            self.extensions_tree.see(item_id)  # Make sure the item is visible
            
            # Get the bounding box of the cell in the "Delete" column
            bbox = self.extensions_tree.bbox(item_id, column="Delete")
            if bbox:  # Only place if bbox is valid
                x, y, width, height = bbox
                checkbutton.place(x=x + width // 2 - 10, y=y, width=20, height=height)
        
        # Enable buttons if we have extensions
        if extension_counts:
            self.delete_button.config(state=tk.NORMAL)
            self.ext_folders_button.config(state=tk.NORMAL)
    
    def browse_folder(self):
        folder_path = filedialog.askdirectory()
        if folder_path:
            self.folder_var.set(folder_path)
    
    def analyze_folder(self):
        """Analyze the folder to find all file extensions"""
        folder_path = self.folder_var.get().strip()
        
        if not folder_path:
            messagebox.showerror("Error", "Please select a folder first.")
            return
            
        if not os.path.isdir(folder_path):
            messagebox.showerror("Error", "The selected path is not a valid folder.")
            return
        
        # Clear log
        self.log_text.delete(1.0, tk.END)
        
        # Show status
        self.status_var.set("Analyzing folder... Please wait.")
        self.root.update()
        
        try:
            # Get file extensions
            extension_counts = get_file_extensions(folder_path)
            
            if not extension_counts:
                self.status_var.set("No files found in the folder.")
                messagebox.showinfo("Analysis Result", "No files found in the selected folder.")
                return
            
            # Update the treeview
            self.update_extensions_treeview(extension_counts)
            
            # Update status
            self.status_var.set(f"Analysis complete. Found {sum(extension_counts.values())} files with {len(extension_counts)} different extensions.")
            
            # Log the results
            self.log(f"File Extension Analysis for {folder_path}:")
            for ext, count in sorted(extension_counts.items(), key=lambda x: x[0]):
                self.log(f"{ext}: {count} files")
            
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred during analysis: {str(e)}")
            self.status_var.set("Error occurred during analysis!")
    
    def log(self, message):
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update()
    
    def process_folder(self):
        """Move files from subfolders to the main folder"""
        # Get the folder path
        folder_path = self.folder_var.get().strip()
        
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
        self.log_text.delete(1.0, tk.END)
        
        # Disable the buttons
        self.process_button.config(state=tk.DISABLED)
        self.analyze_button.config(state=tk.DISABLED)
        self.ext_folders_button.config(state=tk.DISABLED)
        self.delete_button.config(state=tk.DISABLED)
        self.status_var.set("Moving files... Please wait.")
        
        # Redirect stdout to our log
        original_stdout = sys.stdout
        sys.stdout = self
        
        try:
            # Process
            total_files, total_folders, failed = move_files_and_remove_folders(folder_path)
            
            # Show result
            result_message = f"Operation completed!\n\n"
            result_message += f"Files moved: {total_files}\n"
            result_message += f"Folders removed: {total_folders}\n"
            
            if failed > 0:
                result_message += f"Failed operations: {failed} (see log for details)\n"
            
            messagebox.showinfo("Operation Complete", result_message)
            self.status_var.set(f"Done. Moved {total_files} files and removed {total_folders} folders.")
            
            # Auto-analyze after moving
            self.analyze_folder()
        
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
            self.status_var.set("Error occurred!")
        
        finally:
            # Restore stdout
            sys.stdout = original_stdout
            
            # Re-enable the buttons
            self.process_button.config(state=tk.NORMAL)
            self.analyze_button.config(state=tk.NORMAL)
            self.ext_folders_button.config(state=tk.NORMAL if len(self.extension_vars) > 0 else tk.DISABLED)
            self.delete_button.config(state=tk.NORMAL if len(self.extension_vars) > 0 else tk.DISABLED)
    
    def move_to_extension_folders(self):
        """Move files to folders based on their extensions"""
        # Get the folder path
        folder_path = self.folder_var.get().strip()
        
        # Get selected extensions
        extensions_to_move = []
        for ext, var in self.extension_vars.items():
            if var.get():
                extensions_to_move.append(ext)
        
        if not extensions_to_move:
            messagebox.showinfo("No Selection", "No file extensions selected for moving to folders.")
            return
        
        # Confirm
        extensions_str = ", ".join(extensions_to_move)
        confirm = messagebox.askyesno(
            "Confirm Move to Extension Folders",
            f"This will create folders for these extensions:\n\n{extensions_str}\n\n" +
            f"and move all matching files from: {folder_path}\n\n" +
            "into their respective folders. Continue?"
        )
        
        if not confirm:
            return
        
        # Clear log
        self.log_text.delete(1.0, tk.END)
        
        # Disable the buttons
        self.process_button.config(state=tk.DISABLED)
        self.analyze_button.config(state=tk.DISABLED)
        self.ext_folders_button.config(state=tk.DISABLED)
        self.delete_button.config(state=tk.DISABLED)
        self.status_var.set("Moving files to extension folders... Please wait.")
        
        # Redirect stdout to our log
        original_stdout = sys.stdout
        sys.stdout = self
        
        try:
            # Move files to extension folders
            files_moved, folders_created, failed_moves = move_files_to_extension_folders(folder_path, extensions_to_move)
            
            # Show result
            result_message = f"Organization completed!\n\n"
            result_message += f"Folders created: {folders_created}\n"
            result_message += f"Files moved: {files_moved}\n"
            
            if failed_moves > 0:
                result_message += f"Failed moves: {failed_moves} (see log for details)\n"
            
            messagebox.showinfo("Operation Complete", result_message)
            self.status_var.set(f"Done. Created {folders_created} folders and moved {files_moved} files.")
            
            # Re-analyze after moving
            self.analyze_folder()
        
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
            self.status_var.set("Error occurred!")
        
        finally:
            # Restore stdout
            sys.stdout = original_stdout
            
            # Re-enable the buttons
            self.process_button.config(state=tk.NORMAL)
            self.analyze_button.config(state=tk.NORMAL)
            self.ext_folders_button.config(state=tk.NORMAL if len(self.extension_vars) > 0 else tk.DISABLED)
            self.delete_button.config(state=tk.NORMAL if len(self.extension_vars) > 0 else tk.DISABLED)
    
    def delete_selected_extensions(self):
        """Delete files with selected extensions"""
        # Get the folder path
        folder_path = self.folder_var.get().strip()
        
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
        self.log_text.delete(1.0, tk.END)
        
        # Disable the buttons
        self.process_button.config(state=tk.DISABLED)
        self.analyze_button.config(state=tk.DISABLED)
        self.ext_folders_button.config(state=tk.DISABLED)
        self.delete_button.config(state=tk.DISABLED)
        self.status_var.set("Deleting files... Please wait.")
        
        # Redirect stdout to our log
        original_stdout = sys.stdout
        sys.stdout = self
        
        try:
            # Delete files
            files_deleted, failed_deletes = delete_files_by_extension(folder_path, extensions_to_delete)
            
            # Show result
            result_message = f"Deletion completed!\n\n"
            result_message += f"Files deleted: {files_deleted}\n"
            
            if failed_deletes > 0:
                result_message += f"Failed deletions: {failed_deletes} (see log for details)\n"
            
            messagebox.showinfo("Operation Complete", result_message)
            self.status_var.set(f"Done. Deleted {files_deleted} files.")
            
            # Re-analyze after deletion
            self.analyze_folder()
        
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
            self.status_var.set("Error occurred!")
        
        finally:
            # Restore stdout
            sys.stdout = original_stdout
            
            # Re-enable the buttons
            self.process_button.config(state=tk.NORMAL)
            self.analyze_button.config(state=tk.NORMAL)
            self.ext_folders_button.config(state=tk.NORMAL if len(self.extension_vars) > 0 else tk.DISABLED)
            self.delete_button.config(state=tk.NORMAL if len(self.extension_vars) > 0 else tk.DISABLED)
    
    def write(self, message):
        self.log(message.rstrip())
        return len(message)
    
    def flush(self):
        pass
    
    def detect_faces(self):
        """Detect faces in images and copy them to a 'faces' folder"""
        if not OPENCV_AVAILABLE:
            messagebox.showerror("Error", "OpenCV is not available. Please install OpenCV to use face detection.")
            return
        
        # Get the folder path
        folder_path = self.folder_var.get().strip()
        
        if not folder_path:
            messagebox.showerror("Error", "Please select a folder first.")
            return
            
        if not os.path.isdir(folder_path):
            messagebox.showerror("Error", "The selected path is not a valid folder.")
            return
        
        # Create face detection dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Face Detection Options")
        dialog.geometry("400x300")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Dialog content frame
        content_frame = tk.Frame(dialog, padx=20, pady=20)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = tk.Label(content_frame, text="Face Detection", font=("Arial", 14, "bold"))
        title_label.pack(pady=(0, 15))
        
        # Recursively option
        recursively_var = tk.BooleanVar(value=True)
        recursively_check = tk.Checkbutton(content_frame, text="Process subfolders recursively", 
                                         variable=recursively_var)
        recursively_check.pack(anchor=tk.W, pady=5)
        
        # Min face size slider
        min_size_frame = tk.Frame(content_frame)
        min_size_frame.pack(fill=tk.X, pady=5)
        
        min_size_label = tk.Label(min_size_frame, text="Minimum Face Size (px):")
        min_size_label.pack(side=tk.LEFT)
        
        min_size_var = tk.IntVar(value=30)
        min_size_slider = tk.Scale(min_size_frame, from_=10, to=100, orient=tk.HORIZONTAL, 
                                  variable=min_size_var, length=200)
        min_size_slider.pack(side=tk.RIGHT, fill=tk.X, expand=True)
        
        # Confidence threshold slider
        conf_frame = tk.Frame(content_frame)
        conf_frame.pack(fill=tk.X, pady=5)
        
        conf_label = tk.Label(conf_frame, text="Detection Confidence:")
        conf_label.pack(side=tk.LEFT)
        
        conf_var = tk.DoubleVar(value=0.5)
        conf_slider = tk.Scale(conf_frame, from_=0.1, to=0.9, resolution=0.1, orient=tk.HORIZONTAL, 
                              variable=conf_var, length=200)
        conf_slider.pack(side=tk.RIGHT, fill=tk.X, expand=True)
        
        # Create faces folder option
        create_folder_var = tk.BooleanVar(value=True)
        create_folder_check = tk.Checkbutton(content_frame, text="Create 'faces' folder and copy images there", 
                                            variable=create_folder_var)
        create_folder_check.pack(anchor=tk.W, pady=5)
        
        # Info label
        info_label = tk.Label(content_frame, text="This will identify images containing faces and optionally copy them to a 'faces' subfolder.", 
                             wraplength=350)
        info_label.pack(pady=10)
        
        # Buttons frame
        button_frame = tk.Frame(content_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        # Cancel button
        cancel_button = tk.Button(button_frame, text="Cancel", command=dialog.destroy)
        cancel_button.pack(side=tk.RIGHT, padx=5)
        
        # Detect button
        def start_detection():
            dialog.destroy()
            self._perform_face_detection(folder_path, recursively_var.get(), 
                                        min_size_var.get(), conf_var.get(), 
                                        create_folder_var.get())
        
        detect_button = tk.Button(button_frame, text="Detect Faces", command=start_detection, 
                                bg="#FF9800", fg="white")
        detect_button.pack(side=tk.RIGHT, padx=5)
        
        # Center dialog on parent window
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (dialog.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
    
    def _perform_face_detection(self, folder_path, recursively, min_size, confidence, create_folder):
        """Perform the actual face detection"""
        # Clear log
        self.log_text.delete(1.0, tk.END)
        
        # Disable the buttons
        self.process_button.config(state=tk.DISABLED)
        self.analyze_button.config(state=tk.DISABLED)
        self.ext_folders_button.config(state=tk.DISABLED)
        self.delete_button.config(state=tk.DISABLED)
        if hasattr(self, 'detect_faces_button'):
            self.detect_faces_button.config(state=tk.DISABLED)
        self.convert_webp_button.config(state=tk.DISABLED)
        self.status_var.set("Detecting faces in images... Please wait.")
        
        # Redirect stdout to our log
        original_stdout = sys.stdout
        sys.stdout = self
        
        try:
            # Detect faces
            processed, with_faces, total_faces = detect_faces_in_images(
                folder_path, 
                recursively=recursively, 
                min_size=min_size, 
                confidence_threshold=confidence, 
                create_face_folder=create_folder
            )
            
            # Show result
            if processed == 0:
                result_message = "No image files found in the selected folder."
                if not recursively:
                    result_message += "\nTry enabling the 'Process subfolders recursively' option."
            else:
                result_message = f"Face detection completed!\n\n"
                result_message += f"Images processed: {processed}\n"
                result_message += f"Images with faces: {with_faces}\n"
                result_message += f"Total faces detected: {total_faces}\n"
                
                if create_folder and with_faces > 0:
                    faces_folder = os.path.join(folder_path, "faces")
                    result_message += f"\nImages with faces copied to:\n{faces_folder}"
            
            messagebox.showinfo("Face Detection Complete", result_message)
            
            if with_faces > 0:
                self.status_var.set(f"Done. Found faces in {with_faces} of {processed} images.")
            else:
                self.status_var.set(f"Done. No faces detected in {processed} images.")
        
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
            self.status_var.set("Error occurred during face detection!")
        
        finally:
            # Restore stdout
            sys.stdout = original_stdout
            
            # Re-enable the buttons
            self.process_button.config(state=tk.NORMAL)
            self.analyze_button.config(state=tk.NORMAL)
            if hasattr(self, 'detect_faces_button'):
                self.detect_faces_button.config(state=tk.NORMAL)
            self.convert_webp_button.config(state=tk.NORMAL)
            self.ext_folders_button.config(state=tk.NORMAL if len(self.extension_vars) > 0 else tk.DISABLED)
            self.delete_button.config(state=tk.NORMAL if len(self.extension_vars) > 0 else tk.DISABLED)
        
    def convert_webp_images(self):
        """Convert WebP images to JPG format"""
        # Get the folder path
        folder_path = self.folder_var.get().strip()
        
        if not folder_path:
            messagebox.showerror("Error", "Please select a folder first.")
            return
            
        if not os.path.isdir(folder_path):
            messagebox.showerror("Error", "The selected path is not a valid folder.")
            return
        
        # Create conversion dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("WebP to JPG Conversion Options")
        dialog.geometry("400x300")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Dialog content frame
        content_frame = tk.Frame(dialog, padx=20, pady=20)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = tk.Label(content_frame, text="WebP to JPG Conversion", font=("Arial", 14, "bold"))
        title_label.pack(pady=(0, 15))
        
        # Quality slider
        quality_frame = tk.Frame(content_frame)
        quality_frame.pack(fill=tk.X, pady=5)
        
        quality_label = tk.Label(quality_frame, text="JPG Quality:")
        quality_label.pack(side=tk.LEFT)
        
        quality_var = tk.IntVar(value=90)
        quality_slider = tk.Scale(quality_frame, from_=1, to=100, orient=tk.HORIZONTAL, 
                              variable=quality_var, length=200)
        quality_slider.pack(side=tk.RIGHT, fill=tk.X, expand=True)
        
        # Recursively option
        recursively_var = tk.BooleanVar(value=True)
        recursively_check = tk.Checkbutton(content_frame, text="Process subfolders recursively", 
                                       variable=recursively_var)
        recursively_check.pack(anchor=tk.W, pady=5)
        
        # Delete originals option
        delete_var = tk.BooleanVar(value=False)
        delete_check = tk.Checkbutton(content_frame, text="Delete original WebP files after conversion", 
                                  variable=delete_var)
        delete_check.pack(anchor=tk.W, pady=5)
        
        # Warning label
        warning_label = tk.Label(content_frame, text="Note: This operation cannot be undone. Make sure you have a backup.", 
                             fg="red", wraplength=350)
        warning_label.pack(pady=10)
        
        # Buttons frame
        button_frame = tk.Frame(content_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        # Cancel button
        cancel_button = tk.Button(button_frame, text="Cancel", command=dialog.destroy)
        cancel_button.pack(side=tk.RIGHT, padx=5)
        
        # Convert button
        def start_conversion():
            dialog.destroy()
            self._perform_webp_conversion(folder_path, quality_var.get(), 
                                     recursively_var.get(), delete_var.get())
        
        convert_button = tk.Button(button_frame, text="Convert", command=start_conversion, 
                               bg="#9C27B0", fg="white")
        convert_button.pack(side=tk.RIGHT, padx=5)
        
        # Center dialog on parent window
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (dialog.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
    
    def _perform_webp_conversion(self, folder_path, quality, recursively, delete_originals):
        """Perform the actual WebP to JPG conversion"""
        # Clear log
        self.log_text.delete(1.0, tk.END)
        
        # Disable the buttons
        self.process_button.config(state=tk.DISABLED)
        self.analyze_button.config(state=tk.DISABLED)
        self.ext_folders_button.config(state=tk.DISABLED)
        self.delete_button.config(state=tk.DISABLED)
        self.convert_webp_button.config(state=tk.DISABLED)
        self.status_var.set("Converting WebP images... Please wait.")
        
        # Redirect stdout to our log
        original_stdout = sys.stdout
        sys.stdout = self
        
        try:
            # Convert images
            files_converted, failed = convert_webp_to_jpg(
                folder_path, 
                delete_originals=delete_originals, 
                quality=quality, 
                recursively=recursively
            )
            
            # Show result
            if files_converted == 0 and failed == 0:
                result_message = "No WebP images found in the selected folder."
                if not recursively:
                    result_message += "\nTry enabling 'Process subfolders recursively' option."
            else:
                result_message = f"Conversion completed!\n\n"
                result_message += f"Images converted: {files_converted}\n"
                
                if failed > 0:
                    result_message += f"Failed conversions: {failed} (see log for details)\n"
            
            messagebox.showinfo("Conversion Complete", result_message)
            self.status_var.set(f"Done. Converted {files_converted} WebP images to JPG.")
            
            # Re-analyze after conversion
            self.analyze_folder()
        
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
            self.status_var.set("Error occurred during conversion!")
        
        finally:
            # Restore stdout
            sys.stdout = original_stdout
            
            # Re-enable the buttons
            self.process_button.config(state=tk.NORMAL)
            self.analyze_button.config(state=tk.NORMAL)
            self.convert_webp_button.config(state=tk.NORMAL)
            self.ext_folders_button.config(state=tk.NORMAL if len(self.extension_vars) > 0 else tk.DISABLED)
            self.delete_button.config(state=tk.NORMAL if len(self.extension_vars) > 0 else tk.DISABLED)

if __name__ == "__main__":
    root = tk.Tk()
    app = MediaMoverApp(root)
    
    # If running from command line with a path, auto-start
    if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]):
        root.mainloop()
    else:
        root.mainloop()
