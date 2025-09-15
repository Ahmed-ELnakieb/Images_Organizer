import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import importlib.util
import threading

def check_package_installed(package_name):
    """Check if a Python package is installed"""
    return importlib.util.find_spec(package_name) is not None

def install_package(package_name, progress_var, status_label, window):
    """Install a Python package using pip"""
    try:
        status_label.config(text=f"Installing {package_name}...")
        window.update()
        
        # Use subprocess to run pip and capture output
        process = subprocess.Popen(
            [sys.executable, "-m", "pip", "install", package_name],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Read the output line by line
        while True:
            line = process.stdout.readline()
            if not line and process.poll() is not None:
                break
            if line:
                # Update progress - this is approximate
                progress_var.set(progress_var.get() + 2)
                window.update()
        
        # Check for errors
        _, stderr = process.communicate()
        if process.returncode != 0:
            raise Exception(f"Error installing {package_name}: {stderr}")
        
        progress_var.set(100)
        status_label.config(text=f"{package_name} installed successfully!")
        window.update()
        return True
    
    except Exception as e:
        messagebox.showerror("Installation Error", str(e))
        return False

def install_required_packages():
    """Check and install required packages"""
    required_packages = {
        "opencv-python": "OpenCV (Computer Vision Library)",
        "opencv-contrib-python": "OpenCV Contrib Modules",
        "Pillow": "Pillow (PIL Fork, Image Processing Library)"
    }
    
    # Check which packages need to be installed
    packages_to_install = []
    for package, description in required_packages.items():
        pkg_name = package.split("-")[0] if "-" in package else package
        if not check_package_installed(pkg_name.lower()):
            packages_to_install.append((package, description))
    
    # If all packages are installed, return immediately
    if not packages_to_install:
        return True
    
    # Create a Tkinter window for installation progress
    window = tk.Tk()
    window.title("Installing Required Packages")
    window.geometry("500x300")
    window.resizable(False, False)
    
    # Center the window
    window.update_idletasks()
    width = window.winfo_width()
    height = window.winfo_height()
    x = (window.winfo_screenwidth() // 2) - (width // 2)
    y = (window.winfo_screenheight() // 2) - (height // 2)
    window.geometry(f'{width}x{height}+{x}+{y}')
    
    # Create the main frame
    main_frame = tk.Frame(window, padx=20, pady=20)
    main_frame.pack(fill=tk.BOTH, expand=True)
    
    # Title
    title_label = tk.Label(
        main_frame, 
        text="Media File Consolidator Setup", 
        font=("Arial", 16, "bold")
    )
    title_label.pack(pady=(0, 20))
    
    # Info text
    info_text = "Installing required packages:"
    for package, description in packages_to_install:
        info_text += f"\n• {description} ({package})"
    
    info_label = tk.Label(
        main_frame, 
        text=info_text,
        justify=tk.LEFT,
        wraplength=460
    )
    info_label.pack(fill=tk.X, pady=(0, 20))
    
    # Progress bar
    progress_var = tk.DoubleVar()
    progress_bar = ttk.Progressbar(
        main_frame, 
        orient="horizontal", 
        length=460, 
        mode="determinate",
        variable=progress_var
    )
    progress_bar.pack(fill=tk.X, pady=(0, 10))
    
    # Status label
    status_label = tk.Label(main_frame, text="Preparing installation...", anchor=tk.W)
    status_label.pack(fill=tk.X)
    
    # Footer text
    footer_label = tk.Label(
        main_frame, 
        text="This may take a few minutes. Please don't close this window.",
        font=("Arial", 9, "italic")
    )
    footer_label.pack(pady=(20, 0))
    
    # Package installation function
    def install_all_packages():
        total_packages = len(packages_to_install)
        increment_per_package = 100 / total_packages
        current_progress = 0
        
        for i, (package, _) in enumerate(packages_to_install):
            # Set base progress for this package
            progress_var.set(current_progress)
            window.update()
            
            # Install package
            if not install_package(package, progress_var, status_label, window):
                window.destroy()
                return False
            
            # Update progress for next package
            current_progress = (i + 1) * increment_per_package
            progress_var.set(current_progress)
            window.update()
        
        # Finish up
        status_label.config(text="All packages installed successfully!")
        window.update()
        
        # Wait a moment before continuing
        window.after(1500, window.destroy)
    
    # Start installation in a separate thread
    install_thread = threading.Thread(target=install_all_packages)
    install_thread.daemon = True
    install_thread.start()
    
    # Show the window and wait
    window.mainloop()
    
    # Check if all packages are now installed
    for package, _ in packages_to_install:
        pkg_name = package.split("-")[0] if "-" in package else package
        if not check_package_installed(pkg_name.lower()):
            return False
    
    return True

def launch_main_app():
    """Launch the main media consolidator application"""
    # Import the main application module
    from move_all_media import MediaMoverApp
    
    # Create and run the application
    root = tk.Tk()
    app = MediaMoverApp(root)
    
    # If running from command line with a path, auto-start
    if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]):
        app.folder_var.set(sys.argv[1])
        # Auto-analyze if run with a path argument
        root.after(500, app.analyze_folder)
    
    root.mainloop()

if __name__ == "__main__":
    # First check and install required packages
    if install_required_packages():
        # Then launch the main application
        launch_main_app()
    else:
        messagebox.showerror(
            "Setup Error",
            "Failed to install required packages. Please try again or install manually:\n\n"
            "pip install opencv-python opencv-contrib-python Pillow"
        )
