"""About page for the application"""
import customtkinter as ctk
from typing import Optional


def create_about_page(
    parent: ctk.CTkFrame,
    app: ctk.CTk,
    label_font: Optional[ctk.CTkFont] = None,
    button_font: Optional[ctk.CTkFont] = None
) -> ctk.CTkFrame:
    """Create and return the about page frame

    Args:
        parent: Parent frame to attach this page to
        app: The main application instance (for quit command)
        label_font: Font object for labels
        button_font: Font object for buttons
    """
    about_page = ctk.CTkFrame(parent, fg_color="transparent")

    # About page title
    about_label = ctk.CTkLabel(
        about_page,
        text="About Page",
        font=ctk.CTkFont(size=24, weight="bold")
    )
    about_label.pack(pady=20)

    # About page content
    about_content = ctk.CTkLabel(
        about_page,
        text="CustomTkinter Example Application\nVersion 1.0",
        font=label_font
    )
    about_content.pack(pady=10)

    # Exit button
    quit_button = ctk.CTkButton(
        about_page,
        text="Exit Application",
        font=button_font,
        command=app.quit
    )
    quit_button.pack(pady=10)

    return about_page
