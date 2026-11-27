from datetime import datetime


def parse_date(text):
    """'2026-05-20' -> date object (or None if wrong)."""
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def matches(q, name, obj_id, code=""):
    """Search by name (partial) or by ID / code (exact)."""
    q = (q or "").strip().lower()
    if not q:
        return True
    return q in name.lower() or q == str(obj_id) or q == str(code).lower()
