"""CLI for iCloud Calendar Export and Analysis."""

import os
import sys
from datetime import datetime
from typing import Annotated, Optional

import typer
from dotenv import load_dotenv

from calender import __version__
from calender.analyze import analyze
from calender.export import export_calendars

load_dotenv()

app = typer.Typer(help="iCloud Calendar Export and Analysis Tool.")


def version_callback(value: bool):
    if value:
        print(f"calender {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: Annotated[
        bool, typer.Option("--version", "-v", callback=version_callback, is_eager=True)
    ] = False,
):
    """iCloud Calendar Export and Analysis Tool."""
    pass


@app.command()
def export(
    output: Annotated[str, typer.Option("-o", help="Output directory")] = "./output",
    years_back: Annotated[int, typer.Option("-b", help="Years of history to fetch")] = 10,
    years_forward: Annotated[int, typer.Option("-f", help="Years ahead to fetch")] = 2,
):
    """Export iCloud calendar events to CSV."""
    username = os.getenv("ICLOUD_USERNAME")
    password = os.getenv("ICLOUD_APP_PASSWORD")

    if not username or not password:
        print("Error: Set ICLOUD_USERNAME and ICLOUD_APP_PASSWORD in .env")
        raise typer.Exit(1)

    print("iCloud Calendar Export")
    print("=" * 40)

    export_calendars(
        username=username,
        password=password,
        output_dir=output,
        years_back=years_back,
        years_forward=years_forward,
    )


@app.command("list")
def list_calendars(
    input_file: Annotated[str, typer.Option("-i", help="CSV file to read")] = "./output/icloud_all_events.csv",
):
    """List available calendars and event counts."""
    import pandas as pd

    if not os.path.exists(input_file):
        print(f"Error: {input_file} not found. Run 'export' first.")
        raise typer.Exit(1)

    df = pd.read_csv(input_file)
    counts = df["calendar"].value_counts()

    print("Available calendars:")
    print("-" * 30)
    for cal, count in counts.items():
        print(f"  {cal}: {count} events")
    print("-" * 30)
    print(f"Total: {len(df)} events")


@app.command("analyze")
def analyze_cmd(
    input_file: Annotated[str, typer.Option("-i", help="CSV file to analyze")] = "./output/icloud_all_events.csv",
    prompt: Annotated[Optional[str], typer.Option("-p", help="Custom analysis prompt")] = None,
    model: Annotated[str, typer.Option("-m", help="LLM model (litellm format)")] = "gemini/gemini-2.0-flash",
    calendars: Annotated[Optional[list[str]], typer.Option("-c", help="Filter by calendar")] = None,
    start_date: Annotated[Optional[datetime], typer.Option("--from", help="Start date (YYYY-MM-DD)", formats=["%Y-%m-%d"])] = None,
    end_date: Annotated[Optional[datetime], typer.Option("--to", help="End date (YYYY-MM-DD)", formats=["%Y-%m-%d"])] = None,
    max_events: Annotated[int, typer.Option("-n", help="Max events to include")] = 500,
):
    """Analyze calendar events using LLM."""
    if not os.path.exists(input_file):
        print(f"Error: {input_file} not found. Run 'export' first.")
        raise typer.Exit(1)

    print(f"Analyzing {input_file}...")
    if calendars:
        print(f"Calendars: {', '.join(calendars)}")
    if start_date or end_date:
        date_range = f"{start_date.date() if start_date else '...'} to {end_date.date() if end_date else '...'}"
        print(f"Date range: {date_range}")
    print("=" * 40)

    result = analyze(
        csv_path=input_file,
        prompt=prompt,
        model=model,
        calendars=calendars,
        start_date=start_date,
        end_date=end_date,
        max_events=max_events,
    )

    print(result)


if __name__ == "__main__":
    app()
