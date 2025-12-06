from pathlib import Path
from typing import Set
import csv
import sys
from tqdm import tqdm

def extract_emails(
    input_dir: Path,
    output_file: Path,
    pattern: str = "*.csv",) -> int:
    input_dir = Path(input_dir)
    output_file = Path(output_file)
    csv_files = sorted(input_dir.glob(pattern))

    if not csv_files:
        print(f"No CSV files found in {input_dir}")
        return 0

    print(f"{len(csv_files)} CSV file(s) detected\n")

    emails: Set[str] = set()

    for file_path in tqdm(csv_files, desc="Processing files", unit="file"):
        try:
            with file_path.open("r", encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f)

                if not {"affiliation", "email"}.issubset(reader.fieldnames or []):
                    print(f"Missing required columns in {file_path.name}")
                    continue

                rows = list(reader)
                for row in tqdm(
                    rows,
                    desc=f"Rows → {file_path.name}",
                    leave=False,
                    unit="row",
                    position=1,):
                    affiliation = row.get("affiliation", "").strip().lower()
                    email = row.get("email", "").strip().lower()
                    if affiliation == "student" and email:
                        emails.add(email)

        except (csv.Error, UnicodeDecodeError, OSError) as e:
            print(f"Error reading {file_path.name}: {e}")
            continue

    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["email"])
        for email in sorted(emails):
            writer.writerow([email])

    print(f"\nProcessing completed.")
    print(f"Output file: {output_file}")
    print(f"Unique emails: {len(emails)}")
    return len(emails)

if __name__ == "__main__":
    input_dir = Path(r"")
    output_file = Path(r"\clean_mail.csv")

    count = extract_emails(input_dir, output_file)
    if count == 0:
        sys.exit(1)
