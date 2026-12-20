from pathlib import Path
from pprint import pprint
import pdfplumber
import re

url = Path("APSC-111-Syllabus-Fall-2026 v5.pdf")

TABLE_SETTINGS = {
    "vertical_strategy": "text",
    "horizontal_strategy": "lines",
    "snap_tolerance": 5,
    "join_tolerance": 5,
    "text_x_tolerance": 2,
    "text_y_tolerance": 3,
    "intersection_x_tolerance": 15,
}

NOISE_STARTS = (
    "*",
    "alternate",
    "for example",
    "if you",
    "of the",
    "you will",
    "total",
    "subtotal",
    "the ",
    "during ",
)

def table_contains_char(table, target: str = "%") -> bool:
    for row in table:
        if not row or len(row) == 0:
            continue
        for cell in row:
            if cell and target in cell:
                return True
    return False

def create_candidates(tables) -> list:
    if not tables:
        return []
    candidates = []
    for table in tables:
        if table and table_contains_char(table):
            candidates.append(table)
    return candidates

def create_course(course, assignments, grades):
    grades[course] = {
        "course_info": {
        "course_units": None,
        "grade": None,
    },
    "assignments": assignments,
}
def normalize_assignment_name(raw_name) -> str | None:
    if not raw_name:
        return None

    # Normalize whitespace/newlines
    name = " ".join(raw_name.split())

    # Cut off parenthetical notes and dash descriptions
    for sep in (" – ", " - "):
        if sep in name:
            name = name.split(sep, 1)[0].strip()

    # Strip edge punctuation/asterisks
    name = name.strip(" *-–—•:;,(")

    if len(name) < 3 or name.lower().startswith(NOISE_STARTS):
        return None

    return name
def syllabus_opener(url):
    grades = {}
    with pdfplumber.open(url) as pdf:
        page = pdf.pages[0].extract_text() or ""
        course = next((line.strip() for line in page.splitlines() if line.strip()), "Unknown Course")

        for page in pdf.pages:
            
            tables = page.extract_tables(TABLE_SETTINGS) or page.extract_tables()
            candidates = create_candidates(tables)
            assignments = {}
            for table in candidates:
                for row in table:
                    if not row or len(row) == 0:
                        continue
                    for idx, cell in enumerate(row):
                        if cell is None:
                            continue
                        match = re.search(r"(\d+(?:\.\d+)?)\s*%", cell)
                        if match:
                            weight = float(match.group(1)) / 100
                            columns = [(cell or "").splitlines() for cell in row[:idx]]

                            full_label = " ".join(
                                "".join(col[i].strip() for col in columns if i < len(col) and col[i].strip())
                                for i in range(max(map(len, columns)))
                            )
                            

                            name = normalize_assignment_name(full_label)
                            if not name:
                                continue
                            assignments[name] = {
                                "weight" : weight,
                                "grade" : None,
                            }
                            break
            if course not in grades:
                create_course(course, assignments, grades)
            else:
                grades[course]["assignments"].update(assignments)
    return grades

                    
                        