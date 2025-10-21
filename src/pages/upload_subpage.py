"""Upload sub-page for file upload functionality"""
import customtkinter as ctk
from typing import Optional, Callable
import tkinterdnd2 as tkdnd
import json
import os
from ..utils.file_dialog import open_file_dialog


def create_upload_subpage(parent: ctk.CTkFrame, on_upload_complete: Callable[[list, str], None]) -> ctk.CTkFrame:
    """
    Create upload sub-page with drag & drop functionality.

    Args:
        parent: Parent frame
        on_upload_complete: Callback function when upload is complete (records, filename)

    Returns:
        Upload sub-page frame
    """
    upload_page = ctk.CTkFrame(parent, fg_color="transparent")

    # Upload section with modern design
    upload_frame = ctk.CTkFrame(upload_page, fg_color=("#E8E8E8", "#2B2B2B"), corner_radius=15)
    upload_frame.pack(pady=20, padx=40, fill="both", expand=True)

    # Status label
    status_label = ctk.CTkLabel(
        upload_frame,
        text="",
        font=ctk.CTkFont(size=12),
        text_color=("#666666", "#AAAAAA")
    )
    status_label.pack(pady=(10, 0))

    def process_ndjson_file(file_path: str) -> None:
        """Process .ndjson file and update UI"""
        if not file_path.endswith('.ndjson'):
            status_label.configure(
                text="Error: Please select .ndjson files only",
                text_color=("#FF0000", "#FF6666")
            )
            return

        try:
            # Read and parse .ndjson file
            records = []
            file_name = os.path.basename(file_path)

            with open(file_path, 'r', encoding='utf-8') as file:
                for line_num, line in enumerate(file, 1):
                    line = line.strip()
                    if line:  # Skip empty lines
                        try:
                            record = json.loads(line)
                            records.append(record)
                        except json.JSONDecodeError as e:
                            print(f"Error parsing line {line_num}: {e}")

            # Update status
            status_label.configure(
                text=f"Success: {file_name} ({len(records)} records)",
                text_color=("#00AA00", "#66FF66")
            )

            print(f"Successfully uploaded {len(records)} records from: {file_path}")

            # Trigger callback to navigate to next page
            if on_upload_complete and records:
                on_upload_complete(records, file_name)

        except Exception as e:
            status_label.configure(
                text=f"Error: {str(e)}",
                text_color=("#FF0000", "#FF6666")
            )
            print(f"Error reading file: {e}")

    # Drop zone
    drop_zone = ctk.CTkFrame(
        upload_frame,
        fg_color=("#F5F5F5", "#1E1E1E"),
        corner_radius=10,
        border_width=2,
        border_color=("#CCCCCC", "#444444")
    )
    drop_zone.pack(pady=20, padx=20, fill="both", expand=True)

    # Drop zone text
    drop_label = ctk.CTkLabel(
        drop_zone,
        text="Drag and drop .ndjson file here\nor click the button to browse",
        font=ctk.CTkFont(size=14),
        text_color=("#666666", "#AAAAAA")
    )
    drop_label.pack(pady=(40, 20))

    # Browse button
    def browse_file() -> None:
        """Open native OS file browser"""
        file_path = open_file_dialog(
            title="Select NDJSON File",
            filetypes="*.ndjson",
            parent=upload_page.winfo_toplevel()
        )

        if file_path:
            process_ndjson_file(file_path)

    browse_btn = ctk.CTkButton(
        drop_zone,
        text="Browse Files",
        command=browse_file,
        font=ctk.CTkFont(size=13, weight="bold"),
        height=40,
        corner_radius=8,
        fg_color=("#4A90E2", "#3A7BC8"),
        hover_color=("#357ABD", "#2E6AA8")
    )
    browse_btn.pack(pady=(0, 30), padx=40)

    # Drag and drop functionality (if tkinterdnd2 is available)
    try:
        def on_drop(event) -> None:
            """Handle file drop event"""
            file_path = event.data.strip('{}')  # Remove curly braces if present
            process_ndjson_file(file_path)

        drop_zone.drop_target_register(tkdnd.DND_FILES)
        drop_zone.dnd_bind('<<Drop>>', on_drop)

        # Hover effect
        def on_drag_enter(event):
            drop_zone.configure(border_color=("#4A90E2", "#3A7BC8"))

        def on_drag_leave(event):
            drop_zone.configure(border_color=("#CCCCCC", "#444444"))

        drop_zone.dnd_bind('<<DragEnter>>', on_drag_enter)
        drop_zone.dnd_bind('<<DragLeave>>', on_drag_leave)
    except Exception:
        # If tkinterdnd2 is not available, just use the browse button
        pass

    return upload_page
