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



if __name__ == "__main__":
    mcp.run()