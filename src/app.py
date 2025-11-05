import customtkinter as ctk
from src.config import get_config


def create_app() -> ctk.CTk:
    from src.pages import create_home_page, create_settings_page, create_about_page, create_expense_tracker_page

    # Load configuration
    config = get_config()

    app = ctk.CTk()
    app.geometry(f"{config.get('window_width')}x{config.get('window_height')}")
    app.title("CustomTkinter Example")

    app._set_appearance_mode("dark")

    # State variables
    sidebar_visible = {"state": True}
    always_on_top = {"state": config.get("always_on_top")}
    font_size = config.get("font_size")
    font_size_var = ctk.IntVar(value=font_size)

    # Font objects that will be updated
    title_font = ctk.CTkFont(size=int(font_size * 1.4), weight="bold")
    button_font = ctk.CTkFont(size=font_size)
    label_font = ctk.CTkFont(size=font_size)

    # Create sidebar frame
    sidebar = ctk.CTkFrame(app, width=200, corner_radius=0)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    # Sidebar toggle button
    def toggle_sidebar() -> None:
        if sidebar_visible["state"]:
            sidebar.pack_forget()
            sidebar_visible["state"] = False
            toggle_btn.configure(text="☰")
        else:
            sidebar.pack(side="left", fill="y", before=main_frame)
            sidebar_visible["state"] = True
            toggle_btn.configure(text="✕")

    # Sidebar title
    sidebar_title = ctk.CTkLabel(
        sidebar,
        text="Navigation",
        font=title_font
    )
    sidebar_title.pack(pady=20, padx=20)

    # Main content area
    main_frame = ctk.CTkFrame(app, corner_radius=0)
    main_frame.pack(side="right", fill="both", expand=True)

    # Toggle sidebar button in main frame
    toggle_btn = ctk.CTkButton(
        main_frame,
        text="✕",
        font=button_font,
        width=40,
        command=toggle_sidebar
    )
    toggle_btn.place(x=10, y=10)

    # Always on top toggle
    def toggle_always_on_top() -> None:
        always_on_top["state"] = not always_on_top["state"]
        app.attributes("-topmost", always_on_top["state"])
        text = "Always on Top: ON" if always_on_top["state"] else "Always on Top: OFF"
        aot_switch.configure(text=text)

    initial_aot_text = "Always on Top: ON" if always_on_top["state"] else "Always on Top: OFF"
    aot_switch = ctk.CTkButton(
        main_frame,
        text=initial_aot_text,
        font=button_font,
        width=180,
        command=toggle_always_on_top
    )
    aot_switch.place(x=60, y=10)

    # Set initial always on top state
    app.attributes("-topmost", always_on_top["state"])

    # Content container for pages
    content_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
    content_frame.pack(fill="both", expand=True, padx=10, pady=60)

    # Font size change callback
    def on_font_change(size: int) -> None:
        """Update font size for all UI elements"""
        font_size_var.set(size)
        # Update all font objects
        title_font.configure(size=int(size * 1.4))  # Title is 1.4x larger
        button_font.configure(size=size)
        label_font.configure(size=size)
        # Save to config
        config.set("font_size", size)

    # Create page frames from separated files
    home_page = create_home_page(content_frame, label_font)
    expense_tracker_page = create_expense_tracker_page(content_frame, label_font, button_font)
    settings_page = create_settings_page(content_frame, font_size_var, on_font_change)
    about_page = create_about_page(content_frame, app, label_font, button_font)

    # Page switching function
    def show_page(page: ctk.CTkFrame) -> None:
        # Hide all pages
        home_page.pack_forget()
        expense_tracker_page.pack_forget()
        settings_page.pack_forget()
        about_page.pack_forget()

        # Show selected page
        page.pack(fill="both", expand=True)

    # Sidebar navigation buttons
    home_button = ctk.CTkButton(
        sidebar,
        text="Home",
        font=button_font,
        corner_radius=0,
        command=lambda: show_page(home_page)
    )
    home_button.pack(pady=10, padx=20, fill="x")

    expense_button = ctk.CTkButton(
        sidebar,
        text="💰 บันทึกค่าใช้จ่าย",
        font=button_font,
        corner_radius=0,
        command=lambda: show_page(expense_tracker_page)
    )
    expense_button.pack(pady=10, padx=20, fill="x")

    settings_button = ctk.CTkButton(
        sidebar,
        text="Settings",
        font=button_font,
        corner_radius=0,
        command=lambda: show_page(settings_page)
    )
    settings_button.pack(pady=10, padx=20, fill="x")

    about_button = ctk.CTkButton(
        sidebar,
        text="About",
        font=button_font,
        corner_radius=0,
        command=lambda: show_page(about_page)
    )
    about_button.pack(pady=10, padx=20, fill="x")

    # Show home page by default
    show_page(home_page)

    return app