"""Breadcrumb navigation component"""
import customtkinter as ctk
from typing import List, Callable, Optional


def create_breadcrumb(
    parent: ctk.CTkFrame,
    steps: List[str],
    current_step: int,
    on_step_click: Optional[Callable[[int], None]] = None
) -> ctk.CTkFrame:
    """
    Create breadcrumb navigation component.

    Args:
        parent: Parent frame
        steps: List of step names (e.g., ["Upload", "Showcase", "Process"])
        current_step: Index of current active step (0-based)
        on_step_click: Optional callback when a step is clicked (receives step index)

    Returns:
        Breadcrumb frame
    """
    breadcrumb_frame = ctk.CTkFrame(parent, fg_color=("#F0F0F0", "#2A2A2A"), corner_radius=8, height=40)
    breadcrumb_frame.pack(fill="x", pady=(0, 10))
    breadcrumb_frame.pack_propagate(False)

    # Container for breadcrumb items (left-aligned)
    items_container = ctk.CTkFrame(breadcrumb_frame, fg_color="transparent")
    items_container.pack(side="left", padx=15, pady=5)

    for idx, step in enumerate(steps):
        # Determine colors based on step status
        if idx < current_step:
            # Completed step
            text_color = ("#4A90E2", "#3A7BC8")
            font_weight = "normal"
            clickable = on_step_click is not None
        elif idx == current_step:
            # Current step
            text_color = ("#333333", "#FFFFFF")
            font_weight = "bold"
            clickable = False
        else:
            # Future step
            text_color = ("#AAAAAA", "#666666")
            font_weight = "normal"
            clickable = False

        # Step label
        if clickable:
            # Make it a button for clickable steps
            step_label = ctk.CTkButton(
                items_container,
                text=step,
                font=ctk.CTkFont(size=13, weight=font_weight),
                text_color=text_color,
                fg_color="transparent",
                hover_color=("#E0E0E0", "#333333"),
                command=lambda i=idx: on_step_click(i) if on_step_click else None,
                width=80,
                height=30,
                corner_radius=6
            )
        else:
            # Regular label for non-clickable steps
            step_label = ctk.CTkLabel(
                items_container,
                text=step,
                font=ctk.CTkFont(size=13, weight=font_weight),
                text_color=text_color,
                width=80
            )

        step_label.pack(side="left", padx=5)

        # Add separator arrow (except for last item)
        if idx < len(steps) - 1:
            separator = ctk.CTkLabel(
                items_container,
                text=">",
                font=ctk.CTkFont(size=13),
                text_color=("#CCCCCC", "#555555"),
                width=20
            )
            separator.pack(side="left", padx=2)

    return breadcrumb_frame
