# Country Explorer CLI

A command-line tool that gets country data for a region from the REST Countries API, cleans it, and lets you export it to a CSV file.

## Extension Track
**Option B: Data Cleaning.** Records are cleaned and validated, then exported to CSV with `csv.DictWriter`. Standard library modules used: `csv`, `os`, `datetime`.

## API Used
**REST Countries v5 API** (`https://api.restcountries.com/countries/v5/region/{region}`). It needs an API key, read from the `RESTCOUNTRIES_API_KEY` environment variable.

## How to Run
```bash
cd week-10/final-project-1
pip install -r requirements.txt
export RESTCOUNTRIES_API_KEY="your-key-here"   # Windows PowerShell: $env:RESTCOUNTRIES_API_KEY="your-key-here"
python main.py
Sample output is saved in `exports/sample_europe.csv`.
```

## CLI Interactions
1. **Region:** Africa, Americas, Asia, Europe, or Oceania (not case-sensitive).
2. **Minimum population (optional):** press Enter to skip. Commas are allowed (e.g. `50,000,000`).
3. **Export to CSV? (y/n):** `y` saves a timestamped file in `exports/`.

Results are sorted from largest to smallest population. Bad input (invalid region, non-numeric or negative population) prints a message and exits. If the API call fails, the program prints the error and stops. The program also reports how many invalid records were skipped.

## Code Structure
| Function | What it does |
|---|---|
| `get_user_inputs()` | Asks for and validates input |
| `fetch_data()` | Calls the API, returns `[]` on error |
| `coerce_population()` | Converts population to a non-negative `int`, or `None` |
| `is_valid()` | Checks a record has a name and a valid population |
| `clean_data()` | Keeps needed fields, fixes types, skips invalid records |
| `filter_and_sort()` | Applies the population filter and sorts |
| `display_results()` | Prints the table |
| `build_export_path()` | Makes the `exports/` folder and a timestamped filename |
| `export_to_csv()` | Writes the CSV |
| `main()` | Runs the steps in order |

## Data Cleaning Decisions

I included `name`, `capital`, `subregion`, `region`, and `population` in the CSV
and left out the other API fields because the CLI never uses them. Records with
no name or with a missing, negative, or non-numeric population are skipped
entirely, because a default population of 0 would look like real data and distort
the sort and the filter. Missing `capital` and `subregion` values are filled with
`"N/A"`, since some territories have no capital but are still valid countries.
Population is coerced to `int` (handling floats and strings like `"1,234"`) inside
a `try/except`, and `region` is added from the user's choice so each CSV row
describes itself. The program reports how many records were skipped after each run.

A sample export is in `exports/sample_europe.csv`.

## Video Demo
[Watch the walkthrough](https://www.loom.com/share/98bb9549ff1d4603b776468b2411544a)

## Future Improvements
- Ask again on bad input instead of exiting.
- Add unit tests for `clean_data()` and `is_valid()`.