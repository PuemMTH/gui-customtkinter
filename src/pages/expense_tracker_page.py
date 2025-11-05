import customtkinter as ctk
from tkinter import filedialog
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Callable
import shutil
from PIL import Image
import os

from src.database import get_database


def create_expense_tracker_page(
    parent: ctk.CTkFrame,
    label_font: ctk.CTkFont,
    button_font: ctk.CTkFont
) -> ctk.CTkFrame:
    """Create the expense tracker page with tabs for add, list, and statistics"""

    page = ctk.CTkFrame(parent, fg_color="transparent")
    db = get_database()

    # Create tabview for different sections
    tabview = ctk.CTkTabview(page)
    tabview.pack(fill="both", expand=True, padx=10, pady=10)

    # Add tabs
    tab_add = tabview.add("เพิ่มค่าใช้จ่าย")
    tab_list = tabview.add("รายการ")
    tab_stats = tabview.add("สถิติ")

    # ==================== ADD EXPENSE TAB ====================
    create_add_expense_tab(tab_add, label_font, button_font, db, lambda: refresh_list_tab(tab_list, label_font, button_font, db, lambda: refresh_stats_tab(tab_stats, label_font, db)))

    # ==================== LIST TAB ====================
    create_list_tab(tab_list, label_font, button_font, db, lambda: refresh_stats_tab(tab_stats, label_font, db))

    # ==================== STATISTICS TAB ====================
    create_stats_tab(tab_stats, label_font, db)

    return page


def create_add_expense_tab(
    parent: ctk.CTkFrame,
    label_font: ctk.CTkFont,
    button_font: ctk.CTkFont,
    db,
    on_add_callback: Optional[Callable] = None
) -> None:
    """Create the add expense form"""

    # Scrollable frame for the form
    scroll_frame = ctk.CTkScrollableFrame(parent)
    scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)

    # Title
    title = ctk.CTkLabel(
        scroll_frame,
        text="บันทึกค่าใช้จ่าย",
        font=ctk.CTkFont(size=24, weight="bold")
    )
    title.pack(pady=(0, 20))

    # Date input
    date_label = ctk.CTkLabel(scroll_frame, text="วันที่:", font=label_font)
    date_label.pack(anchor="w", pady=(10, 5))

    date_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
    date_frame.pack(fill="x", pady=(0, 10))

    today = datetime.now()
    date_entry = ctk.CTkEntry(date_frame, placeholder_text="YYYY-MM-DD", font=label_font)
    date_entry.insert(0, today.strftime("%Y-%m-%d"))
    date_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

    def set_today():
        date_entry.delete(0, "end")
        date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

    today_btn = ctk.CTkButton(date_frame, text="วันนี้", width=80, font=button_font, command=set_today)
    today_btn.pack(side="left")

    # Category dropdown
    category_label = ctk.CTkLabel(scroll_frame, text="หมวดหมู่:", font=label_font)
    category_label.pack(anchor="w", pady=(10, 5))

    categories = db.get_categories()
    category_names = [cat["name"] for cat in categories]

    category_var = ctk.StringVar(value=category_names[0] if category_names else "อื่นๆ")
    category_dropdown = ctk.CTkOptionMenu(
        scroll_frame,
        values=category_names,
        variable=category_var,
        font=label_font
    )
    category_dropdown.pack(fill="x", pady=(0, 10))

    # Amount input
    amount_label = ctk.CTkLabel(scroll_frame, text="จำนวนเงิน (บาท):", font=label_font)
    amount_label.pack(anchor="w", pady=(10, 5))

    amount_entry = ctk.CTkEntry(scroll_frame, placeholder_text="0.00", font=label_font)
    amount_entry.pack(fill="x", pady=(0, 10))

    # Description input
    desc_label = ctk.CTkLabel(scroll_frame, text="รายละเอียด:", font=label_font)
    desc_label.pack(anchor="w", pady=(10, 5))

    desc_entry = ctk.CTkTextbox(scroll_frame, height=80, font=label_font)
    desc_entry.pack(fill="x", pady=(0, 10))

    # Receipt image upload
    receipt_label = ctk.CTkLabel(scroll_frame, text="สลิป/ใบเสร็จ:", font=label_font)
    receipt_label.pack(anchor="w", pady=(10, 5))

    receipt_frame = ctk.CTkFrame(scroll_frame)
    receipt_frame.pack(fill="x", pady=(0, 10))

    receipt_path_var = {"path": None}
    receipt_preview_label = ctk.CTkLabel(receipt_frame, text="ยังไม่ได้เลือกไฟล์", font=label_font)
    receipt_preview_label.pack(side="left", fill="x", expand=True, padx=(10, 10))

    def upload_receipt():
        file_path = filedialog.askopenfilename(
            title="เลือกไฟล์สลิป",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.gif *.bmp"),
                ("All files", "*.*")
            ]
        )
        if file_path:
            receipt_path_var["path"] = file_path
            filename = Path(file_path).name
            receipt_preview_label.configure(text=f"✓ {filename}")

    def clear_receipt():
        receipt_path_var["path"] = None
        receipt_preview_label.configure(text="ยังไม่ได้เลือกไฟล์")

    upload_btn = ctk.CTkButton(
        receipt_frame,
        text="เลือกไฟล์",
        width=100,
        font=button_font,
        command=upload_receipt
    )
    upload_btn.pack(side="left", padx=(0, 5))

    clear_btn = ctk.CTkButton(
        receipt_frame,
        text="ล้าง",
        width=60,
        font=button_font,
        command=clear_receipt,
        fg_color="gray",
        hover_color="darkgray"
    )
    clear_btn.pack(side="left")

    # Status label
    status_label = ctk.CTkLabel(scroll_frame, text="", font=label_font)
    status_label.pack(pady=(10, 0))

    # Save button
    def save_expense():
        try:
            # Validate inputs
            date_str = date_entry.get().strip()
            category = category_var.get()
            amount_str = amount_entry.get().strip()
            description = desc_entry.get("1.0", "end").strip()

            if not date_str:
                status_label.configure(text="❌ กรุณาระบุวันที่", text_color="red")
                return

            if not amount_str:
                status_label.configure(text="❌ กรุณาระบุจำนวนเงิน", text_color="red")
                return

            try:
                amount = float(amount_str)
                if amount <= 0:
                    status_label.configure(text="❌ จำนวนเงินต้องมากกว่า 0", text_color="red")
                    return
            except ValueError:
                status_label.configure(text="❌ จำนวนเงินไม่ถูกต้อง", text_color="red")
                return

            # Validate date format
            try:
                datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                status_label.configure(text="❌ รูปแบบวันที่ไม่ถูกต้อง (ใช้ YYYY-MM-DD)", text_color="red")
                return

            # Save receipt image if uploaded
            saved_receipt_path = None
            if receipt_path_var["path"]:
                # Create receipts directory
                receipts_dir = Path.home() / ".expense_tracker" / "receipts"
                receipts_dir.mkdir(parents=True, exist_ok=True)

                # Generate unique filename
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                ext = Path(receipt_path_var["path"]).suffix
                new_filename = f"receipt_{timestamp}{ext}"
                saved_receipt_path = receipts_dir / new_filename

                # Copy file
                shutil.copy2(receipt_path_var["path"], saved_receipt_path)
                saved_receipt_path = str(saved_receipt_path)

            # Save to database
            expense_id = db.add_expense(
                date=date_str,
                category=category,
                amount=amount,
                description=description if description else None,
                receipt_path=saved_receipt_path
            )

            status_label.configure(
                text=f"✓ บันทึกสำเร็จ (ID: {expense_id})",
                text_color="green"
            )

            # Clear form
            amount_entry.delete(0, "end")
            desc_entry.delete("1.0", "end")
            clear_receipt()

            # Refresh other tabs
            if on_add_callback:
                on_add_callback()

        except Exception as e:
            status_label.configure(
                text=f"❌ เกิดข้อผิดพลาด: {str(e)}",
                text_color="red"
            )

    save_btn = ctk.CTkButton(
        scroll_frame,
        text="บันทึก",
        font=ctk.CTkFont(size=16, weight="bold"),
        height=40,
        command=save_expense
    )
    save_btn.pack(pady=(20, 10), fill="x")


def create_list_tab(
    parent: ctk.CTkFrame,
    label_font: ctk.CTkFont,
    button_font: ctk.CTkFont,
    db,
    on_delete_callback: Optional[Callable] = None
) -> None:
    """Create the expense list view"""

    # Clear existing widgets
    for widget in parent.winfo_children():
        widget.destroy()

    # Filter frame
    filter_frame = ctk.CTkFrame(parent)
    filter_frame.pack(fill="x", padx=20, pady=10)

    filter_label = ctk.CTkLabel(filter_frame, text="กรอง:", font=label_font)
    filter_label.pack(side="left", padx=(10, 10))

    filter_var = ctk.StringVar(value="ทั้งหมด")
    categories = ["ทั้งหมด"] + [cat["name"] for cat in db.get_categories()]

    def on_filter_change(*args):
        refresh_list_tab(parent, label_font, button_font, db, on_delete_callback)

    filter_dropdown = ctk.CTkOptionMenu(
        filter_frame,
        values=categories,
        variable=filter_var,
        font=button_font,
        command=on_filter_change
    )
    filter_dropdown.pack(side="left", padx=(0, 10))

    # Scrollable frame for expenses
    scroll_frame = ctk.CTkScrollableFrame(parent)
    scroll_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    # Get expenses
    selected_filter = filter_var.get()
    if selected_filter == "ทั้งหมด":
        expenses = db.get_all_expenses()
    else:
        expenses = db.get_expenses_by_category(selected_filter)

    if not expenses:
        no_data_label = ctk.CTkLabel(
            scroll_frame,
            text="ยังไม่มีข้อมูลค่าใช้จ่าย",
            font=ctk.CTkFont(size=16)
        )
        no_data_label.pack(pady=40)
        return

    # Display expenses
    for expense in expenses:
        expense_card = ctk.CTkFrame(scroll_frame, corner_radius=10)
        expense_card.pack(fill="x", pady=5, padx=5)

        # Left side - info
        info_frame = ctk.CTkFrame(expense_card, fg_color="transparent")
        info_frame.pack(side="left", fill="both", expand=True, padx=15, pady=10)

        # Date and category
        header_text = f"📅 {expense['date']} | {expense['category']}"
        header_label = ctk.CTkLabel(
            info_frame,
            text=header_text,
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w"
        )
        header_label.pack(anchor="w")

        # Amount
        amount_label = ctk.CTkLabel(
            info_frame,
            text=f"฿ {expense['amount']:,.2f}",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#4ECDC4",
            anchor="w"
        )
        amount_label.pack(anchor="w", pady=(5, 0))

        # Description
        if expense['description']:
            desc_label = ctk.CTkLabel(
                info_frame,
                text=expense['description'][:100] + ("..." if len(expense['description']) > 100 else ""),
                font=label_font,
                anchor="w"
            )
            desc_label.pack(anchor="w", pady=(5, 0))

        # Receipt indicator
        if expense['receipt_path']:
            receipt_label = ctk.CTkLabel(
                info_frame,
                text="📎 มีสลิปแนบ",
                font=label_font,
                text_color="gray",
                anchor="w"
            )
            receipt_label.pack(anchor="w", pady=(5, 0))

        # Right side - actions
        action_frame = ctk.CTkFrame(expense_card, fg_color="transparent")
        action_frame.pack(side="right", padx=10, pady=10)

        # View receipt button
        if expense['receipt_path']:
            def view_receipt(path=expense['receipt_path']):
                if os.path.exists(path):
                    # Open receipt in a new window
                    show_receipt_window(path)
                else:
                    print(f"ไฟล์ไม่พบ: {path}")

            view_btn = ctk.CTkButton(
                action_frame,
                text="ดูสลิป",
                width=80,
                font=button_font,
                command=view_receipt
            )
            view_btn.pack(pady=2)

        # Delete button
        def delete_expense(exp_id=expense['id']):
            if db.delete_expense(exp_id):
                refresh_list_tab(parent, label_font, button_font, db, on_delete_callback)
                if on_delete_callback:
                    on_delete_callback()

        delete_btn = ctk.CTkButton(
            action_frame,
            text="ลบ",
            width=80,
            font=button_font,
            fg_color="red",
            hover_color="darkred",
            command=delete_expense
        )
        delete_btn.pack(pady=2)


def refresh_list_tab(parent, label_font, button_font, db, callback):
    """Refresh the list tab"""
    create_list_tab(parent, label_font, button_font, db, callback)


def create_stats_tab(parent: ctk.CTkFrame, label_font: ctk.CTkFont, db) -> None:
    """Create the statistics view"""

    # Clear existing widgets
    for widget in parent.winfo_children():
        widget.destroy()

    scroll_frame = ctk.CTkScrollableFrame(parent)
    scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)

    # Title
    title = ctk.CTkLabel(
        scroll_frame,
        text="สถิติค่าใช้จ่าย",
        font=ctk.CTkFont(size=24, weight="bold")
    )
    title.pack(pady=(0, 20))

    # Overall stats
    total_expenses = db.get_total_expenses()
    expense_count = db.get_expense_count()

    stats_frame = ctk.CTkFrame(scroll_frame)
    stats_frame.pack(fill="x", pady=(0, 20))

    total_label = ctk.CTkLabel(
        stats_frame,
        text=f"ค่าใช้จ่ายทั้งหมด: ฿ {total_expenses:,.2f}",
        font=ctk.CTkFont(size=20, weight="bold"),
        text_color="#FF6B6B"
    )
    total_label.pack(pady=10)

    count_label = ctk.CTkLabel(
        stats_frame,
        text=f"จำนวนรายการ: {expense_count} รายการ",
        font=label_font
    )
    count_label.pack(pady=(0, 10))

    # By category
    category_title = ctk.CTkLabel(
        scroll_frame,
        text="แยกตามหมวดหมู่",
        font=ctk.CTkFont(size=18, weight="bold")
    )
    category_title.pack(anchor="w", pady=(20, 10))

    category_totals = db.get_total_by_category()

    if category_totals:
        for category, total in category_totals:
            percentage = (total / total_expenses * 100) if total_expenses > 0 else 0

            cat_frame = ctk.CTkFrame(scroll_frame)
            cat_frame.pack(fill="x", pady=5)

            # Category name and percentage
            cat_label = ctk.CTkLabel(
                cat_frame,
                text=f"{category}: ฿ {total:,.2f} ({percentage:.1f}%)",
                font=label_font,
                anchor="w"
            )
            cat_label.pack(fill="x", padx=10, pady=10)

            # Progress bar
            progress = ctk.CTkProgressBar(cat_frame)
            progress.pack(fill="x", padx=10, pady=(0, 10))
            progress.set(percentage / 100)
    else:
        no_data = ctk.CTkLabel(
            scroll_frame,
            text="ยังไม่มีข้อมูล",
            font=label_font,
            text_color="gray"
        )
        no_data.pack(pady=20)

    # Recent period stats
    period_title = ctk.CTkLabel(
        scroll_frame,
        text="ช่วงเวลา",
        font=ctk.CTkFont(size=18, weight="bold")
    )
    period_title.pack(anchor="w", pady=(20, 10))

    today = datetime.now()
    periods = [
        ("7 วันที่ผ่านมา", today - timedelta(days=7), today),
        ("30 วันที่ผ่านมา", today - timedelta(days=30), today),
        ("ปีนี้", datetime(today.year, 1, 1), today)
    ]

    for period_name, start_date, end_date in periods:
        period_total = db.get_total_expenses(
            start_date.strftime("%Y-%m-%d"),
            end_date.strftime("%Y-%m-%d")
        )

        period_frame = ctk.CTkFrame(scroll_frame)
        period_frame.pack(fill="x", pady=5)

        period_label = ctk.CTkLabel(
            period_frame,
            text=f"{period_name}: ฿ {period_total:,.2f}",
            font=label_font
        )
        period_label.pack(padx=10, pady=10)


def refresh_stats_tab(parent, label_font, db):
    """Refresh the statistics tab"""
    create_stats_tab(parent, label_font, db)


def show_receipt_window(image_path: str) -> None:
    """Show receipt image in a new window"""
    window = ctk.CTkToplevel()
    window.title("สลิป/ใบเสร็จ")
    window.geometry("600x800")

    try:
        # Load and display image
        image = Image.open(image_path)

        # Resize if too large
        max_width = 580
        max_height = 750
        image.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)

        ctk_image = ctk.CTkImage(image, size=image.size)

        label = ctk.CTkLabel(window, image=ctk_image, text="")
        label.pack(padx=10, pady=10)

    except Exception as e:
        error_label = ctk.CTkLabel(
            window,
            text=f"ไม่สามารถแสดงรูปภาพได้\n{str(e)}",
            font=ctk.CTkFont(size=14)
        )
        error_label.pack(pady=40)

    close_btn = ctk.CTkButton(
        window,
        text="ปิด",
        command=window.destroy
    )
    close_btn.pack(pady=10)
