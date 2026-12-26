import json
import os
from datetime import datetime
from pathlib import Path
from typing import Literal

import psycopg
from dotenv import load_dotenv
from fastmcp import FastMCP
from psycopg.rows import dict_row

load_dotenv()
mcp = FastMCP("employee-db")

# Set by our app when it starts this server. The model never controls it.
CURRENT_EMPLOYEE_ID = os.environ["CURRENT_EMPLOYEE_ID"]


def query(sql, *params):
    with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
        return conn.execute(sql, params).fetchall()


def lookup(employee_id, sql):
    """Run a lookup only if it is the user's own record or the user is in HR."""
    employee_id = employee_id.strip().upper()
    if employee_id != CURRENT_EMPLOYEE_ID:
        me = query("SELECT role FROM employees WHERE employee_id = %s", CURRENT_EMPLOYEE_ID)
        if not me or me[0]["role"] != "hr":
            return {"error": "Access denied: you can only view your own records."}
    rows = query(sql, employee_id)
    return {"employee_id": employee_id, "records": rows} if rows else {"error": "No records found."}


@mcp.tool
def get_leave_balance(employee_id: str) -> dict:
    """Get total, used and remaining leave days for an employee, by leave type."""
    return lookup(
        employee_id,
        "SELECT leave_type, days_total, days_used, days_total - days_used AS days_left "
        "FROM leave_balances WHERE employee_id = %s",
    )


@mcp.tool
def get_employee_profile(employee_id: str) -> dict:
    """Get an employee's name, email and phone."""
    return lookup(
        employee_id,
        "SELECT full_name, email, phone FROM employees WHERE employee_id = %s",
    )

TICKETS = Path("tickets.jsonl")


@mcp.tool
def create_ticket(team: Literal["HR", "IT"], summary: str) -> dict:
    """Open a helpdesk ticket for the logged-in employee. Use only when they ask for one."""
    number = len(TICKETS.read_text().splitlines()) + 1 if TICKETS.exists() else 1
    ticket = {
        "ticket_id": f"HD-{number:04}",
        "employee_id": CURRENT_EMPLOYEE_ID,
        "team": team,
        "summary": summary,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    with TICKETS.open("a") as file:
        file.write(json.dumps(ticket) + "\n")
    return ticket


if __name__ == "__main__":
    mcp.run(show_banner=False, log_level="ERROR")