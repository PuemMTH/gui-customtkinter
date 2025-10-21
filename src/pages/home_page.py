"""Home page for the application with multi-step workflow"""
import customtkinter as ctk
from typing import Optional
from .upload_subpage import create_upload_subpage
from .showcase_subpage import create_showcase_subpage
from ..components.breadcrumb import create_breadcrumb


def create_home_page(parent: ctk.CTkFrame, label_font: Optional[ctk.CTkFont] = None) -> ctk.CTkFrame:
    """Create and return the home page frame with multi-step navigation"""
    home_page = ctk.CTkFrame(parent, fg_color="transparent")

    # State management
    state = {
        "current_step": 0,
        "steps": ["Upload", "Showcase", "Process"],
        "uploaded_data": {"records": [], "file_name": ""}
    }

    # Breadcrumb navigation (will be updated dynamically)
    breadcrumb_container = ctk.CTkFrame(home_page, fg_color="transparent")
    breadcrumb_container.pack(pady=(10, 5), padx=40, fill="x")

    # Content container for sub-pages
    content_container = ctk.CTkFrame(home_page, fg_color="transparent")
    content_container.pack(fill="both", expand=True)

    # Current page reference
    current_page_ref = {"page": None}

    def update_breadcrumb():
        """Update breadcrumb navigation"""
        for widget in breadcrumb_container.winfo_children():
            widget.destroy()

        create_breadcrumb(
            breadcrumb_container,
            steps=state["steps"],
            current_step=state["current_step"],
            on_step_click=navigate_to_step
        )

    def navigate_to_step(step_index: int):
        """Navigate to a specific step"""
        # Only allow navigation to completed steps
        if step_index < state["current_step"]:
            state["current_step"] = step_index
            show_current_page()

    def show_current_page():
        """Display the current page based on current_step"""
        # Clear current page
        if current_page_ref["page"]:
            current_page_ref["page"].destroy()

        # Update breadcrumb
        update_breadcrumb()

        # Show appropriate page
        if state["current_step"] == 0:
            # Upload page
            current_page_ref["page"] = create_upload_subpage(
                content_container,
                on_upload_complete=on_upload_complete
            )
        elif state["current_step"] == 1:
            # Showcase page
            current_page_ref["page"] = create_showcase_subpage(
                content_container,
                records=state["uploaded_data"]["records"],
                file_name=state["uploaded_data"]["file_name"],
                on_next=on_showcase_next
            )
        elif state["current_step"] == 2:
            # Process page (placeholder for now)
            current_page_ref["page"] = create_process_placeholder(content_container)

        current_page_ref["page"].pack(fill="both", expand=True)

    def on_upload_complete(records: list, file_name: str):
        """Callback when upload is complete"""
        state["uploaded_data"]["records"] = records
        state["uploaded_data"]["file_name"] = file_name

        # Navigate to showcase page
        state["current_step"] = 1
        show_current_page()

    def on_showcase_next():
        """Callback when user clicks next from showcase page"""
        state["current_step"] = 2
        show_current_page()

    def go_back_to_showcase():
        """Navigate back to showcase page"""
        state["current_step"] = 1
        show_current_page()

    def create_process_placeholder(parent: ctk.CTkFrame) -> ctk.CTkFrame:
        """Placeholder for process page"""
        process_page = ctk.CTkFrame(parent, fg_color="transparent")

        placeholder_frame = ctk.CTkFrame(process_page, fg_color=("#E8E8E8", "#2B2B2B"), corner_radius=15)
        placeholder_frame.pack(pady=20, padx=40, fill="both", expand=True)

        placeholder_label = ctk.CTkLabel(
            placeholder_frame,
            text="Process Page\n(Coming Soon)",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=("#666666", "#AAAAAA")
        )
        placeholder_label.pack(expand=True, pady=50)

        # Back button
        back_btn = ctk.CTkButton(
            placeholder_frame,
            text="Back to Showcase",
            command=go_back_to_showcase,
            font=ctk.CTkFont(size=13, weight="bold"),
            height=35,
            corner_radius=8,
            fg_color=("#4A90E2", "#3A7BC8"),
            hover_color=("#357ABD", "#2E6AA8")
        )
        back_btn.pack(pady=(0, 30))

        return process_page

    # Initialize with upload page
    show_current_page()

    return home_page
