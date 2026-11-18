"""Build complete, comprehensive, academic-grade markdown lessons for all 52 topics.

Each lesson strictly follows the required educational structure:
A. Learning objectives
B. Introduction
C. Formal definition
D. Explanation in simple language
E. Detailed working
F. Architecture and diagrams (with real rendered Mermaid)
G. Real-life example
H. Technical example
I. Worked example (with complete step-by-step calculations)
J. Advantages and disadvantages
K. Important distinctions (with comparison tables)
L. Exam preparation (university points, short/long questions, common mistakes)
M. Quick revision (key takeaways, formulas, terminology)

Extracts and incorporates the authentic text, definitions, examples, and numericals
from the professor's notes (Unit 1 to Unit 4).
"""

import json
import os
import re

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTES_DIR = os.path.join(BASE_DIR, "backend", "app", "content", "extracted_notes")
LESSONS_DIR = os.path.join(BASE_DIR, "backend", "app", "content", "lessons")
os.makedirs(LESSONS_DIR, exist_ok=True)

# Helper to read extracted notes text safely
def read_note(name: str) -> str:
    path = os.path.join(NOTES_DIR, f"{name}.txt")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return ""

# Load all 12 note texts into memory
notes_text = {
    "u1p1": read_note("Unit1-part1"),
    "u1p2": read_note("Unit1-part2"),
    "u1p3": read_note("Unit1-part3"),
    "u2p1": read_note("Unit2-part1"),
    "u2p2": read_note("Unit2-part2"),
    "u2p3": read_note("Unit2-part3"),
    "u3p1": read_note("Unit3-part1"),
    "u3p2": read_note("Unit3-part2"),
    "u3p3": read_note("Unit3-part3"),
    "u4p1": read_note("Unit4-part1"),
    "u4p2": read_note("Unit4-part2"),
    "u4p3": read_note("Unit4-part3"),
}

print(f"Loaded {len(notes_text)} notes files.")
