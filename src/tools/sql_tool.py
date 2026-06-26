import sqlite3
import re

DB_PATH = "data/database.db"

# Blocked SQL keywords for safety
BLOCKED_KEYWORDS = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "TRUNCATE"]

# Database schema description for the LLM
DB_SCHEMA = """
Database Schema:

Table: customers
- customer_id (INTEGER, PRIMARY KEY)
- name (TEXT)
- email (TEXT)
- age (INTEGER)
- region (TEXT): North, South, East, West
- is_member (INTEGER): 1=member, 0=non-member
- join_date (TEXT)

Table: products
- product_id (INTEGER, PRIMARY KEY)
- name (TEXT)
- category (TEXT): Electronics, Clothing, Books
- price (REAL)
- stock_quantity (INTEGER)

Table: orders
- order_id (INTEGER, PRIMARY KEY)
- customer_id (INTEGER, FOREIGN KEY)
- order_date (TEXT)
- total_amount (REAL)
- discount_pct (REAL)
- status (TEXT): completed, returned
- returned (INTEGER): 1=returned, 0=not returned

Table: order_items
- item_id (INTEGER, PRIMARY KEY)
- order_id (INTEGER, FOREIGN KEY)
- product_id (INTEGER, FOREIGN KEY)
- quantity (INTEGER)
- unit_price (REAL)
"""


def validate_sql(sql: str) -> tuple[bool, str]:
    """
    Validate SQL query for safety.
    Returns (is_valid, error_message).
    """
    sql_upper = sql.upper()
    for keyword in BLOCKED_KEYWORDS:
        pattern = r'\b' + keyword + r'\b'
        if re.search(pattern, sql_upper):
            return False, f"Query blocked: '{keyword}' operations are not allowed. Only SELECT queries are permitted."

    if not sql_upper.strip().startswith("SELECT"):
        return False, "Only SELECT queries are allowed."

    return True, ""


def execute_sql(sql: str) -> str:
    """
    Execute a SQL query and return results as formatted string.
    """
    is_valid, error = validate_sql(sql)
    if not is_valid:
        return f"SQL Validation Error: {error}"

    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(sql)
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            return "Query executed successfully but returned no results."

        # Format results as table
        columns = rows[0].keys()
        output = " | ".join(columns) + "\n"
        output += "-" * (len(output) - 1) + "\n"
        for row in rows[:20]:  # Limit to 20 rows
            output += " | ".join(str(row[col]) for col in columns) + "\n"

        if len(rows) > 20:
            output += f"\n... and {len(rows) - 20} more rows."

        return output

    except sqlite3.Error as e:
        return f"SQL Execution Error: {str(e)}"
    except Exception as e:
        return f"Unexpected error: {str(e)}"


def get_schema() -> str:
    """Return the database schema description."""
    return DB_SCHEMA