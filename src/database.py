import sqlite3
import os
from datetime import datetime
from typing import Optional, List, Dict, Tuple
from pathlib import Path


class ExpenseDatabase:
    """Database manager for expense tracking application"""

    def __init__(self, db_path: str = "expenses.db"):
        """Initialize database connection and create tables if they don't exist"""
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row  # Enable column access by name
        self.cursor = self.conn.cursor()
        self._create_tables()

    def _create_tables(self) -> None:
        """Create necessary tables for the expense tracker"""
        # Expenses table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                description TEXT,
                receipt_path TEXT,
                created_at TEXT NOT NULL
            )
        """)

        # Categories table for predefined categories
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                color TEXT
            )
        """)

        # Insert default categories if table is empty
        self.cursor.execute("SELECT COUNT(*) FROM categories")
        if self.cursor.fetchone()[0] == 0:
            default_categories = [
                ("อาหาร", "#FF6B6B"),
                ("เดินทาง", "#4ECDC4"),
                ("ช้อปปิ้ง", "#95E1D3"),
                ("บิลค่าใช้จ่าย", "#F38181"),
                ("สุขภาพ", "#AA96DA"),
                ("บันเทิง", "#FCBAD3"),
                ("การศึกษา", "#A8D8EA"),
                ("อื่นๆ", "#FFFFD2")
            ]
            self.cursor.executemany(
                "INSERT INTO categories (name, color) VALUES (?, ?)",
                default_categories
            )

        self.conn.commit()

    def add_expense(
        self,
        date: str,
        category: str,
        amount: float,
        description: Optional[str] = None,
        receipt_path: Optional[str] = None
    ) -> int:
        """Add a new expense record"""
        created_at = datetime.now().isoformat()
        self.cursor.execute(
            """
            INSERT INTO expenses (date, category, amount, description, receipt_path, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (date, category, amount, description, receipt_path, created_at)
        )
        self.conn.commit()
        return self.cursor.lastrowid

    def get_all_expenses(self, limit: Optional[int] = None) -> List[Dict]:
        """Get all expenses, optionally limited"""
        query = "SELECT * FROM expenses ORDER BY date DESC, created_at DESC"
        if limit:
            query += f" LIMIT {limit}"

        self.cursor.execute(query)
        return [dict(row) for row in self.cursor.fetchall()]

    def get_expenses_by_date_range(
        self,
        start_date: str,
        end_date: str
    ) -> List[Dict]:
        """Get expenses within a date range"""
        self.cursor.execute(
            """
            SELECT * FROM expenses
            WHERE date BETWEEN ? AND ?
            ORDER BY date DESC, created_at DESC
            """,
            (start_date, end_date)
        )
        return [dict(row) for row in self.cursor.fetchall()]

    def get_expenses_by_category(self, category: str) -> List[Dict]:
        """Get all expenses for a specific category"""
        self.cursor.execute(
            """
            SELECT * FROM expenses
            WHERE category = ?
            ORDER BY date DESC
            """,
            (category,)
        )
        return [dict(row) for row in self.cursor.fetchall()]

    def delete_expense(self, expense_id: int) -> bool:
        """Delete an expense by ID"""
        self.cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        self.conn.commit()
        return self.cursor.rowcount > 0

    def update_expense(
        self,
        expense_id: int,
        date: Optional[str] = None,
        category: Optional[str] = None,
        amount: Optional[float] = None,
        description: Optional[str] = None,
        receipt_path: Optional[str] = None
    ) -> bool:
        """Update an existing expense"""
        updates = []
        values = []

        if date is not None:
            updates.append("date = ?")
            values.append(date)
        if category is not None:
            updates.append("category = ?")
            values.append(category)
        if amount is not None:
            updates.append("amount = ?")
            values.append(amount)
        if description is not None:
            updates.append("description = ?")
            values.append(description)
        if receipt_path is not None:
            updates.append("receipt_path = ?")
            values.append(receipt_path)

        if not updates:
            return False

        values.append(expense_id)
        query = f"UPDATE expenses SET {', '.join(updates)} WHERE id = ?"

        self.cursor.execute(query, values)
        self.conn.commit()
        return self.cursor.rowcount > 0

    def get_categories(self) -> List[Dict]:
        """Get all categories"""
        self.cursor.execute("SELECT * FROM categories ORDER BY name")
        return [dict(row) for row in self.cursor.fetchall()]

    def add_category(self, name: str, color: str = "#CCCCCC") -> int:
        """Add a new category"""
        try:
            self.cursor.execute(
                "INSERT INTO categories (name, color) VALUES (?, ?)",
                (name, color)
            )
            self.conn.commit()
            return self.cursor.lastrowid
        except sqlite3.IntegrityError:
            return -1  # Category already exists

    def get_total_by_category(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> List[Tuple[str, float]]:
        """Get total expenses grouped by category"""
        if start_date and end_date:
            self.cursor.execute(
                """
                SELECT category, SUM(amount) as total
                FROM expenses
                WHERE date BETWEEN ? AND ?
                GROUP BY category
                ORDER BY total DESC
                """,
                (start_date, end_date)
            )
        else:
            self.cursor.execute(
                """
                SELECT category, SUM(amount) as total
                FROM expenses
                GROUP BY category
                ORDER BY total DESC
                """
            )

        return [(row[0], row[1]) for row in self.cursor.fetchall()]

    def get_total_expenses(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> float:
        """Get total of all expenses"""
        if start_date and end_date:
            self.cursor.execute(
                """
                SELECT SUM(amount) FROM expenses
                WHERE date BETWEEN ? AND ?
                """,
                (start_date, end_date)
            )
        else:
            self.cursor.execute("SELECT SUM(amount) FROM expenses")

        result = self.cursor.fetchone()[0]
        return result if result else 0.0

    def get_expense_count(self) -> int:
        """Get total number of expenses"""
        self.cursor.execute("SELECT COUNT(*) FROM expenses")
        return self.cursor.fetchone()[0]

    def close(self) -> None:
        """Close the database connection"""
        self.conn.close()


# Singleton instance
_db_instance: Optional[ExpenseDatabase] = None


def get_database() -> ExpenseDatabase:
    """Get or create the database instance"""
    global _db_instance
    if _db_instance is None:
        # Store database in user's home directory or app directory
        db_dir = Path.home() / ".expense_tracker"
        db_dir.mkdir(exist_ok=True)
        db_path = db_dir / "expenses.db"
        _db_instance = ExpenseDatabase(str(db_path))
    return _db_instance
