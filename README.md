## Attendance MCP Server

An MCP server that tracks attendance per course and tells an LLM(here: Claude) client how many classes you can still skip. Built with Python, FastMCP and SQLite. 

## What it does

You tell Claude your attendance in plain language ("DBMS: 40 classes in the semester, 20 held, I attended 15"). The model calls the server's tools, and the server does the calculation and stores the data. The model is only used to turn your sentence into tool arguments, and the numbers come from code.

The rule it implements: the required percentage (default 75%) is checked **per course, at the end of the semester**.


## Tools

| Tool              |                         Purpose                             |
|-------------------|-------------------------------------------------------------|
| `add_course`      | Register a course with total, held and attended classes     |
| `get_status`      | Current %, best-case %, classes you can still skip, verdict |
| `mark_class`      | Record one class as attended or missed                      |
| `can_skip_or_not` | Check whether skipping the next `n` classes is safe         |
| `set_attendance`  | Overwrite held and attended counts (to fix a mistake)       |
| `update_course`   | Change the total classes or the required percentage         |

The verdict is `safe`, `tight` (you must attend every remaining class) or `impossible` (the percentage can't be reached any more).

## How the calculation works

needed           = ceil(required_percent * total / 100)
remaining        = total - held
must_attend_more = max(0, needed - attended)
can_skip         = remaining - must_attend_more

All arithmetic uses integers, so exact boundaries (like exactly 75%) are never affected by floating-point error.

## Setup

Requires Python 3.10 or newer and Claude Desktop.

1. Clone the repo and create a virtual environment.
2. Install dependencies: `pip install -r requirements.txt`
3. Add the server to Claude Desktop (Settings → Developer → Edit Config):

```json
{
  "mcpServers": {
    "attendance": {
      "command": "C:/path/to/python.exe",
      "args": ["C:/path/to/attendance_mcp/server.py"]
    }
  }
}
```

4. Fully quit and reopen Claude Desktop. `attendance` should appear as running.

The SQLite database (`attendance.db`) is created next to `server.py` on first use.

## Project structure

- `calc.py`: input validation and the attendance calculation (no I/O)
- `db.py`: SQLite storage
- `server.py`: the MCP tools

