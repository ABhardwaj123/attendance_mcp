from fastmcp import FastMCP
from calc import check_inputs , get_verdict
import db

mcp = FastMCP("attendance")

db.init_db()

def load_course(course):
    row = db.get_course(course)
    if row is None:
        raise ValueError(f"Course '{course}' not found. Add it first with add_course.")
    return row



def verdict_for(row):
    return get_verdict(row["held"], row["attended"], row["total"], row["required_percent"])

