"""Native OS file dialog utilities"""
import os
import platform
import subprocess
from typing import Optional


def open_native_file_dialog(title: str = "Select File", filetypes: Optional[str] = None) -> Optional[str]:
    """
    Open native OS file dialog and return selected file path.

    Args:
        title: Dialog window title
        filetypes: File filter (e.g., "*.ndjson" for Linux zenity)

    Returns:
        Selected file path or None if cancelled
    """
    system = platform.system()
    file_path = None

    try:
        if system == "Windows":
            # Windows: Use PowerShell to open Windows Forms OpenFileDialog
            filter_str = f'NDJSON files (*.ndjson)|*.ndjson|All files (*.*)|*.*' if filetypes else 'All files (*.*)|*.*'
            ps_script = f'''
            Add-Type -AssemblyName System.Windows.Forms
            $FileBrowser = New-Object System.Windows.Forms.OpenFileDialog
            $FileBrowser.Filter = "{filter_str}"
            $FileBrowser.Title = "{title}"
            $FileBrowser.ShowDialog() | Out-Null
            $FileBrowser.FileName
            '''
            result = subprocess.run(
                ["powershell", "-Command", ps_script],
                capture_output=True,
                text=True
            )
            file_path = result.stdout.strip()

        elif system == "Darwin":  # macOS
            # macOS: Use osascript (AppleScript) to open Finder dialog
            script = f'''
            tell application "System Events"
                activate
                set theFile to choose file with prompt "{title}" of type {{"ndjson", "public.data"}}
                return POSIX path of theFile
            end tell
            '''
            result = subprocess.run(
                ["osascript", "-e", script],
                capture_output=True,
                text=True
            )
            file_path = result.stdout.strip()

        elif system == "Linux":
            # Linux: Try to use zenity, kdialog, or yad
            try:
                filter_arg = f"--file-filter={filetypes}" if filetypes else ""
                cmd = ["zenity", "--file-selection", f"--title={title}"]
                if filter_arg:
                    cmd.append(filter_arg)

                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True
                )
                file_path = result.stdout.strip()
            except FileNotFoundError:
                # If zenity is not available, return None to trigger fallback
                return None

        else:
            # Unknown OS - return None to trigger fallback
            return None

        # Return the file path if it exists
        if file_path and os.path.exists(file_path):
            return file_path
        return None

    except Exception as e:
        print(f"Error opening native dialog: {e}")
        return None


def open_file_dialog_fallback(title: str = "Select File", parent=None) -> Optional[str]:
    """
    Fallback to tkinter file dialog if native dialog fails.

    Args:
        title: Dialog window title
        parent: Parent tkinter window

    Returns:
        Selected file path or None if cancelled
    """
    try:
        from tkinter import filedialog
        file_path = filedialog.askopenfilename(
            title=title,
            filetypes=[("NDJSON files", "*.ndjson"), ("All files", "*.*")],
            parent=parent
        )
        return file_path if file_path else None
    except Exception as e:
        print(f"Error opening fallback dialog: {e}")
        return None


def open_file_dialog(title: str = "Select File", filetypes: Optional[str] = "*.ndjson", parent=None) -> Optional[str]:
    """
    Open file dialog using native OS dialog, with fallback to tkinter.

    Args:
        title: Dialog window title
        filetypes: File filter (e.g., "*.ndjson")
        parent: Parent tkinter window (used for fallback)

    Returns:
        Selected file path or None if cancelled
    """
    # Try native dialog first
    file_path = open_native_file_dialog(title, filetypes)

    # Fallback to tkinter if native dialog failed or not available
    if file_path is None:
        file_path = open_file_dialog_fallback(title, parent)

    return file_path
