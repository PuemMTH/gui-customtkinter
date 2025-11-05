"""Pages module for the application"""
from .home_page import create_home_page
from .settings_page import create_settings_page
from .about_page import create_about_page
from .expense_tracker_page import create_expense_tracker_page

__all__ = ["create_home_page", "create_settings_page", "create_about_page", "create_expense_tracker_page"]
