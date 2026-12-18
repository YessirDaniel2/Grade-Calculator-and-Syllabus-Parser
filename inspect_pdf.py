from pathlib import Path
import pdfplumber

PDF_PATH = Path("APSC-111-Syllabus-Fall-2026 v5.pdf")

with pdfplumber.open(PDF_PATH) as pdf:
    print(f"Total Pages: {len(pdf.pages)}")
    for page_num, page in enumerate(pdf.pages, start=1):
        print(f"=== PAGE {page_num} TEXT ===")
        text = page.extract_text()
        print(text if text else "[No selectable text found on this page]")

        tables = page.extract_table()
        if tables:
            print((f"\n--- PAGE {page_num} TABLES ({len(tables)} found) ---"))
            for t_idx, table in enumerate(tables, start=1):
                print(f"Table {t_idx}:")
                for row in table:
                    print("  ", row)
        print("\n" + "=" * 40 + "\n")