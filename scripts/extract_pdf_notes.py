"""Extract and inspect text from the 12 professor PDF notes."""

import os
from pypdf import PdfReader

PDF_DIR = "professor's PDF notes"
OUTPUT_DIR = "backend/app/content/extracted_notes"
os.makedirs(OUTPUT_DIR, exist_ok=True)

files = sorted(os.listdir(PDF_DIR))
for fname in files:
    if not fname.endswith(".pdf"):
        continue
    fpath = os.path.join(PDF_DIR, fname)
    reader = PdfReader(fpath)
    base_name = os.path.splitext(fname)[0]
    out_path = os.path.join(OUTPUT_DIR, f"{base_name}.txt")

    full_text = []
    for idx, page in enumerate(reader.pages):
        page_text = page.extract_text() or ""
        full_text.append(f"--- PAGE {idx + 1} ---\n{page_text}")

    with open(out_path, "w", encoding="utf-8") as out:
        out.write("\n\n".join(full_text))

    print(f"Extracted {fname} ({len(reader.pages)} pages) -> {out_path}")
