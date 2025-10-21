"""Home page for the application"""
import customtkinter as ctk
from typing import Optional


def create_home_page(parent: ctk.CTkFrame, label_font: Optional[ctk.CTkFont] = None) -> ctk.CTkFrame:
    """Create and return the home page frame"""
    home_page = ctk.CTkFrame(parent, fg_color="transparent")

    # Home page title
    home_label = ctk.CTkLabel(
        home_page,
        text="Home Page",
        font=ctk.CTkFont(size=24, weight="bold")
    )
    home_label.pack(pady=20)

    # Home page content
    home_content = ctk.CTkLabel(
        home_page,
        text="Hello from gui-customtkinter!\nThis is the home page.",
        font=label_font
    )
    home_content.pack(pady=10)

    return home_page
