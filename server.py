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


@mcp.tool
def add_course(name: str , total: int , held: int , attended: int , required_percent: int = 75) -> dict:
    """
    Register a course with its current attendance so it can be tracked.

    Use this when the user first tells you about a new course.
    - name: course name, e.g. "DBMS" , "OS"
    - total: total number of classes in the semester for this course
    - held: number of classes conducted so far in this semester for this course
    - attended: number of those held classes the user was present for
    - required_percent: minimum attendance percentage to be maintained, default is set to 75
    Returns the attendance verdict for the course.
    """

    try:
        if not name.strip():
            raise ValueError("Course name cannot be empty")

        check_inputs(held , attended , total , required_percent)
        db.add_course(name , total , held , attended , required_percent)
        # **get_verdict is used to unpack dictionary
        return {"course": name , **get_verdict(held , attended , total , required_percent)}
    
    except ValueError as e:
        return {"error": str(e)}



@mcp.tool
def get_status(course: str) -> dict:
    """
    Get the current attendance status of a course: current percentage,
    how many more classes can be skipped, and whether the user is safe,
    tight (must attend every remaining class) or impossible (cannot reach
    the required percentage any more). Always use this tool instead of
    calculating attendance yourself.
    """

    try:

        row = load_course(course)
        return {"course":  course , **verdict_for(row)}
    
    except ValueError as e:
        return {"error": str(e)}




@mcp.tool
def mark_class(course: str , was_present: bool) -> dict:
    """
    Record one class that was just held for a course

    Use this when user says that they attended or missed one single class today
    - course: course name , as added earlier
    - was_present: true if the user attended this class , false if they were absent

    Returns the updated attendance verdict
    """

    try:

        row = load_course(course)
        new_held = row["held"] + 1
        new_attended = row["attended"] + (1 if was_present else 0)
        check_inputs(new_held , new_attended , row["total"], row["required_percent"])
        db.update_counts(course, new_held, new_attended)
        return {"course": course, **get_verdict(new_held, new_attended, row["total"], row["required_percent"])}
    
    except ValueError as e:
        return {"error": str(e)}




@mcp.tool
def can_skip_or_not(course: str , n: int) -> dict:
    """
    Check whether the user can skip the next n classes of a course and still reach
    the required percentage by the end of the semester
    - course: course name
    - n: number of classes the user wants to skip
    Always use this tool instead of calculating manually
    """
    try:    

        if n < 0:
            raise ValueError("n cannot be negative")

        row = load_course(course)
        v = verdict_for(row)
        allowed = v["verdict"] != "impossible" and n <= v["can_skip"]
        result = {
            "course": course,
            "can_skip_n": allowed,
            "n": n,
            "max_skippable": v["can_skip"],
            "verdict_now": v["verdict"],
        }

        if n <= v["classes_remaining"]:
            best = (row["attended"] + v["classes_remaining"] - n) * 100 / row["total"]
            result["best_case_percentage_after"] = round(best, 2)
        return result
    
    except ValueError as e:
        return {"error": str(e)}



@mcp.tool
def update_course(course: str, total: int | None = None, required_percent: int | None = None) -> dict:
    """Change the total number of classes in the semester, or the required
    attendance percentage, for a course that already exists.

    Use this when the user says the course has more or fewer classes than
    they first said, or that the required percentage is different.
    - course: course name
    - total: new number of classes in the WHOLE semester (omit to keep the current value)
    - required_percent: new minimum attendance percentage (omit to keep the current value)
    Does not change classes held or attended; use set_attendance for that.
    """
    try:
        if total is None and required_percent is None:
            raise ValueError("Provide total, required_percent, or both")
        row = load_course(course)
        # Keep the stored value for anything the user did not give
        new_total = row["total"] if total is None else total
        new_percent = row["required_percent"] if required_percent is None else required_percent
        # Validate against the unchanged held/attended (e.g. total can't drop below held)
        check_inputs(row["held"], row["attended"], new_total, new_percent)
        db.update_limits(course, new_total, new_percent)
        return {"course": course, **get_verdict(row["held"], row["attended"], new_total, new_percent)}
    except ValueError as e:
        return {"error": str(e)}
    


@mcp.tool
def set_attendance(course: str, held: int, attended: int) -> dict:
    """Overwrite the classes held and classes attended for an existing course.

    Use this when the user wants to correct their numbers, e.g. "I made a
    mistake, it's actually 22 held and 18 attended". The values are the NEW
    TOTALS, not increments.
    - course: course name
    - held: total classes conducted so far
    - attended: how many of those the user was present for
    For a single class that just happened, use mark_class instead.
    """
    try:
        row = load_course(course)
        # Validate against the stored total and percentage before saving
        check_inputs(held, attended, row["total"], row["required_percent"])
        db.update_counts(course, held, attended)
        return {"course": course, **get_verdict(held, attended, row["total"], row["required_percent"])}
    except ValueError as e:
        return {"error": str(e)}

    

if __name__ == "__main__":
    mcp.run()