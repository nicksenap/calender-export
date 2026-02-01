# calender

Export iCloud Calendar events to CSV and analyze them with LLM.

## Setup

```bash
# Install dependencies
uv sync

# Configure credentials
cp .env.example .env
# Edit .env with your credentials
```

**Required credentials:**
- `ICLOUD_USERNAME` - Your Apple ID email
- `ICLOUD_APP_PASSWORD` - App-specific password from [appleid.apple.com](https://appleid.apple.com)
- `GEMINI_API_KEY` - For analysis feature, get from [aistudio.google.com/apikey](https://aistudio.google.com/apikey)

## Usage

### Export

```bash
# Export all calendars to CSV
uv run calender export

# Export with custom date range
uv run calender export --years-back 5 --years-forward 1

# Export to specific directory
uv run calender export -o ./my-exports
```

### List calendars

```bash
# Show available calendars and event counts
uv run calender list
```

### Analyze

```bash
# Analyze all events (uses Gemini by default)
uv run calender analyze

# Filter by calendar
uv run calender analyze -c Work -c Personal

# Filter by date range
uv run calender analyze --from 2024-01-01 --to 2024-12-31

# Combine filters
uv run calender analyze -c Work --from 2024-01-01 -p "Summarize my work meetings"

# Use a different model
uv run calender analyze -m "gpt-4o"               # needs OPENAI_API_KEY
uv run calender analyze -m "claude-sonnet-4-20250514"  # needs ANTHROPIC_API_KEY
```

## Output

CSV files are saved to `./output/` by default:
- `icloud_all_events.csv` - All events combined
- `<CalendarName>_events.csv` - Per-calendar exports

Columns: `summary`, `start`, `end`, `location`, `description`, `uid`, `created`, `last_modified`, `calendar`
