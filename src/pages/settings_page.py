"""Settings page for the application"""
import customtkinter as ctk
from typing import Optional, Callable
from src.config import get_config


def create_settings_page(
    parent: ctk.CTkFrame,
    font_size_var: Optional[ctk.IntVar] = None,
    on_font_change: Optional[Callable[[int], None]] = None
) -> ctk.CTkFrame:
    """Create and return the settings page frame

    Args:
        parent: Parent frame to attach this page to
        font_size_var: tkinter Variable for font size
        on_font_change: Callback function when font size changes
    """
    settings_page = ctk.CTkFrame(parent, fg_color="transparent")

    # Settings page title
    settings_label = ctk.CTkLabel(
        settings_page,
        text="Settings Page",
        font=ctk.CTkFont(size=24, weight="bold")
    )
    settings_label.pack(pady=20)

    # Font size settings
    font_frame = ctk.CTkFrame(settings_page)
    font_frame.pack(pady=20, padx=40, fill="x")

    font_title = ctk.CTkLabel(
        font_frame,
        text="Font Size Settings",
        font=ctk.CTkFont(size=16, weight="bold")
    )
    font_title.pack(pady=10)

    # Font size slider
    font_size_label = ctk.CTkLabel(
        font_frame,
        text=f"Font Size: {font_size_var.get() if font_size_var else 14}"
    )
    font_size_label.pack(pady=5)

    def slider_callback(value: float) -> None:
        """Update font size label and trigger callback"""
        font_size_label.configure(text=f"Font Size: {int(value)}")
        if on_font_change:
            on_font_change(int(value))

    font_slider = ctk.CTkSlider(
        font_frame,
        from_=10,
        to=24,
        number_of_steps=14,
        command=slider_callback,
        width=300
    )
    if font_size_var:
        font_slider.set(font_size_var.get())
    font_slider.pack(pady=10)

    # Font size presets
    preset_frame = ctk.CTkFrame(font_frame, fg_color="transparent")
    preset_frame.pack(pady=10)

    def set_font_size(size: int) -> None:
        """Set font size to preset value"""
        font_slider.set(size)
        slider_callback(size)

    small_btn = ctk.CTkButton(
        preset_frame,
        text="Small (12)",
        width=100,
        command=lambda: set_font_size(12)
    )
    small_btn.pack(side="left", padx=5)

    medium_btn = ctk.CTkButton(
        preset_frame,
        text="Medium (14)",
        width=100,
        command=lambda: set_font_size(14)
    )
    medium_btn.pack(side="left", padx=5)

    large_btn = ctk.CTkButton(
        preset_frame,
        text="Large (18)",
        width=100,
        command=lambda: set_font_size(18)
    )
    large_btn.pack(side="left", padx=5)

    # Reset settings button
    def reset_settings() -> None:
        """Reset all settings to defaults"""
        config = get_config()
        config.reset()
        # Reset font size to default
        default_size = config.get("font_size")
        set_font_size(default_size)

    reset_btn = ctk.CTkButton(
        font_frame,
        text="Reset to Defaults",
        fg_color="red",
        hover_color="darkred",
        command=reset_settings
    )
    reset_btn.pack(pady=20)

    # Info label
    info_label = ctk.CTkLabel(
        settings_page,
        text=f"Config file: {get_config().config_path}",
        font=ctk.CTkFont(size=10),
        text_color="gray"
    )
    info_label.pack(pady=10, side="bottom")

    return settings_page
