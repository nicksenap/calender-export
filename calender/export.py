"""Export iCloud Calendar events to CSV via CalDAV."""

import os
from datetime import datetime, timedelta

import caldav
import pandas as pd
from icalendar import Calendar


def connect_to_icloud(username: str, password: str) -> caldav.Principal:
    """Establish connection to iCloud CalDAV server."""
    client = caldav.DAVClient(
        url="https://caldav.icloud.com",
        username=username,
        password=password,
    )
    return client.principal()


def extract_event_data(event) -> list[dict]:
    """Extract relevant fields from an iCalendar event."""
    cal = Calendar.from_ical(event.data)

    events_data = []
    for component in cal.walk():
        if component.name == "VEVENT":
            event_dict = {
                "summary": str(component.get("summary", "")),
                "start": component.get("dtstart").dt
                if component.get("dtstart")
                else None,
                "end": component.get("dtend").dt if component.get("dtend") else None,
                "location": str(component.get("location", "")),
                "description": str(component.get("description", "")),
                "uid": str(component.get("uid", "")),
                "created": component.get("created").dt
                if component.get("created")
                else None,
                "last_modified": component.get("last-modified").dt
                if component.get("last-modified")
                else None,
            }
            events_data.append(event_dict)

    return events_data


def export_calendars(
    username: str,
    password: str,
    output_dir: str = "./output/",
    years_back: int = 10,
    years_forward: int = 2,
) -> pd.DataFrame:
    """Fetch all iCloud calendars and export events to CSV files."""
    os.makedirs(output_dir, exist_ok=True)

    principal = connect_to_icloud(username, password)
    calendars = principal.calendars()

    all_events = []
    start_date = datetime.now() - timedelta(days=365 * years_back)
    end_date = datetime.now() + timedelta(days=365 * years_forward)

    for calendar in calendars:
        cal_name = calendar.name
        print(f"Processing calendar: {cal_name}")

        try:
            events = calendar.search(
                start=start_date, end=end_date, expand=True, event=True
            )

            for event in events:
                event_data_list = extract_event_data(event)
                for event_data in event_data_list:
                    event_data["calendar"] = cal_name
                    all_events.append(event_data)

        except Exception as e:
            print(f"Error fetching from {cal_name}: {e}")

    df = pd.DataFrame(all_events)

    if df.empty:
        print("No events found.")
        return df

    # Normalize datetime columns to UTC
    for col in ["start", "end", "created", "last_modified"]:
        df[col] = pd.to_datetime(df[col], errors="coerce", utc=True)

    # Export all events
    all_events_path = os.path.join(output_dir, "icloud_all_events.csv")
    df.to_csv(all_events_path, index=False)
    print(f"Exported all events to: {all_events_path}")

    # Export per-calendar CSVs
    for cal_name in df["calendar"].unique():
        cal_df = df[df["calendar"] == cal_name]
        safe_name = "".join(c if c.isalnum() else "_" for c in cal_name)
        cal_path = os.path.join(output_dir, f"{safe_name}_events.csv")
        cal_df.to_csv(cal_path, index=False)

    print(f"\nTotal: {len(all_events)} events exported")
    return df
