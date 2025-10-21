"""Showcase sub-page for displaying uploaded data"""
import customtkinter as ctk
from typing import Optional, Callable
import json
import platform

def create_showcase_subpage(parent: ctk.CTkFrame, records: list, file_name: str, on_next: Optional[Callable] = None) -> ctk.CTkFrame:
    """
    Create showcase sub-page to display uploaded data.

    Args:
        parent: Parent frame
        records: List of parsed records from .ndjson file
        file_name: Name of the uploaded file
        on_next: Optional callback for navigating to next step

    Returns:
        Showcase sub-page frame
    """
    showcase_page = ctk.CTkFrame(parent, fg_color="transparent")
    
    # Header section
    # header_frame = ctk.CTkFrame(showcase_page, fg_color=("#E8E8E8", "#2B2B2B"), corner_radius=15)
    # header_frame.pack(pady=(20, 10), padx=40, fill="x")

    # file_info_label = ctk.CTkLabel(
    #     header_frame,
    #     text=f"File: {file_name} | Records: {len(records)}",
    #     font=ctk.CTkFont(size=16, weight="bold"),
    #     text_color=("#333333", "#CCCCCC")
    # )
    # file_info_label.pack(pady=15, padx=20)

    # Content section with scrollable frame
    content_frame = ctk.CTkFrame(showcase_page, fg_color=("#E8E8E8", "#2B2B2B"), corner_radius=15)
    content_frame.pack(pady=(10, 20), padx=40, fill="both", expand=True)

    # Scrollable frame for records
    scrollable_frame = ctk.CTkScrollableFrame(
        content_frame,
        fg_color="transparent",
        corner_radius=0,
        orientation="vertical",
    )
    scrollable_frame.pack(pady=15, padx=15, fill="both", expand=True)
    
    # Fix mouse wheel scrolling
    def on_mouse_wheel(event):
        if platform.system() == "Windows":
            scrollable_frame._parent_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        elif platform.system() == "Darwin":  # macOS
            scrollable_frame._parent_canvas.yview_scroll(int(-1 * event.delta), "units")
        else:  # Linux
            if event.num == 4:
                scrollable_frame._parent_canvas.yview_scroll(-1, "units")
            elif event.num == 5:
                scrollable_frame._parent_canvas.yview_scroll(1, "units")
    
    # Bind to the scrollable frame and its canvas
    scrollable_frame.bind("<Enter>", lambda e: scrollable_frame.focus_set())
    scrollable_frame.bind_all("<MouseWheel>", on_mouse_wheel)
    if platform.system() == "Linux":
        scrollable_frame.bind_all("<Button-4>", on_mouse_wheel)
        scrollable_frame.bind_all("<Button-5>", on_mouse_wheel)

    # Display records
    display_limit = min(50, len(records))  # Show first 50 records

    for idx, record in enumerate(records[:display_limit], 1):
        # Record container
        record_frame = ctk.CTkFrame(
            scrollable_frame,
            fg_color=("#F5F5F5", "#1E1E1E"),
            corner_radius=8
        )
        record_frame.pack(pady=5, padx=5, fill="x")

        # Record number
        record_num_label = ctk.CTkLabel(
            record_frame,
            text=f"Record {idx}",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=("#4A90E2", "#3A7BC8")
        )
        record_num_label.pack(anchor="w", pady=(8, 4), padx=12)

        # Record data (formatted JSON)
        try:
            record_text = json.dumps(record, indent=2, ensure_ascii=False)
        except Exception:
            record_text = str(record)

        record_data_label = ctk.CTkLabel(
            record_frame,
            text=record_text[:500] + ("..." if len(record_text) > 500 else ""),  # Limit display length
            font=ctk.CTkFont(size=12, family="monospace"),
            text_color=("#555555", "#AAAAAA"),
            justify="left",
            anchor="w"
        )
        record_data_label.pack(anchor="w", pady=(0, 8), padx=12)

    # Show message if there are more records
    if len(records) > display_limit:
        more_label = ctk.CTkLabel(
            scrollable_frame,
            text=f"... and {len(records) - display_limit} more records",
            font=ctk.CTkFont(size=13, slant="italic"),
            text_color=("#666666", "#999999")
        )
        more_label.pack(pady=10)

    # Action buttons at the bottom
    button_frame = ctk.CTkFrame(showcase_page, fg_color="transparent")
    button_frame.pack(pady=(0, 20), padx=40, fill="x")

    # Statistics summary
    stats_label = ctk.CTkLabel(
        button_frame,
        text=f"Showing {display_limit} of {len(records)} records",
        font=ctk.CTkFont(size=13),
        text_color=("#666666", "#999999")
    )
    stats_label.pack(side="left", padx=10)

    # Next button (if callback provided)
    if on_next:
        next_btn = ctk.CTkButton(
            button_frame,
            text="Next Step",
            command=on_next,
            font=ctk.CTkFont(size=13, weight="bold"),
            height=35,
            corner_radius=8,
            fg_color=("#4A90E2", "#3A7BC8"),
            hover_color=("#357ABD", "#2E6AA8")
        )
        next_btn.pack(side="right", padx=10)

    return showcase_page