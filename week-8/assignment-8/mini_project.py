import csv

clean_rows = []
skipped_rows = []
rows_attempted = 0

try:
    with open("../data/messy_data.csv", "r", newline="") as f:
        reader = csv.DictReader(f)
        for row_num, row in enumerate(reader, start=1):
            rows_attempted += 1

            if None in row:
                skipped_rows.append(f"Row {row_num}: extra column detected — skipped")
                continue

            try:
                name = (row["name"] or "").strip()
                category = (row["category"] or "").strip()
                if not name or not category:
                    raise ValueError("missing name or category")
                amount = float((row["amount"] or "").strip())
                clean_rows.append({"name": name, "category": category, "amount": amount})
            except ValueError as e:
                skipped_rows.append(f"Row {row_num}: ValueError — {e}")
            except KeyError as e:
                skipped_rows.append(f"Row {row_num}: KeyError — {e}")

except FileNotFoundError:
    print('Error: "messy_data.csv" was not found.')
    exit()

print("=== CSV Report ===")
print(f"Rows attempted:  {rows_attempted}")
print(f"Rows parsed:     {len(clean_rows)}")
print(f"Rows skipped:    {len(skipped_rows)}")

print("\nSkipped rows:")
for item in skipped_rows:
    print(f"  {item}")

print("\nClean data:")
for row in clean_rows:
    print(f"  {row['name']} | {row['category']} | ${row['amount']:.2f}")