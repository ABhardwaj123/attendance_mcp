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

        check_inputs(held , attended , total , required_percent)
        db.add_course(name , total , held , attended , required_percent)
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




if __name__ == "__main__":
    mcp.run()