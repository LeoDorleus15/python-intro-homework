# Country Explorer CLI

A command-line tool that fetches regional country data from the **REST Countries v5 API**, cleans nested JSON records into structured Python dictionaries, and lets users filter countries by minimum population.

## API Used
- **REST Countries v5 API** (`https://api.restcountries.com/countries/v5/region/{region}`)
- Requires an API key, read from the `RESTCOUNTRIES_API_KEY` environment variable.

## Installation & Setup
1. Clone the repository and switch to the project branch:
   ```bash
   git checkout week-10-final-project
   ```
2. Install the dependency:
   ```bash
   pip install requests
   ```
3. Set your API key:
   ```bash
   # macOS / Linux
   export RESTCOUNTRIES_API_KEY="your-key-here"

   # Windows (PowerShell)
   $env:RESTCOUNTRIES_API_KEY="your-key-here"
   ```

## Usage
```bash
python main.py
```
You will be prompted for:
1. **A region**: Africa, Americas, Asia, Europe, or Oceania (not case-sensitive).
2. **A minimum population** (optional): press Enter to show all countries. Commas are allowed (e.g. `50,000,000`).

Results show each country's name, capital, and population, sorted from largest to smallest.

## Error Handling
- Missing API key: prints a message and exits.
- Network errors, timeouts, and bad HTTP status codes: prints the error and returns an empty list.
- Invalid JSON in the response: prints a parse error and returns an empty list.
- Invalid region, non-numeric population, or negative population: prints a message and exits.
- Missing fields in a record: filled with defaults (`Unknown`, `N/A`, or `0`).

## Code Structure
| Function | Responsibility |
|---|---|
| `get_user_inputs()` | Prompts for and validates user input |
| `fetch_data()` | Calls the API and returns raw records (`[]` on error) |
| `process_data()` | Cleans, filters, and sorts the records |
| `display_results()` | Prints the formatted table |
| `main()` | Connects the steps |

## Future Improvements
- Re-prompt on invalid input instead of exiting.
- Add unit tests for `process_data()` using sample data.