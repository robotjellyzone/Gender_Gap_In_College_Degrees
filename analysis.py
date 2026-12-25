"""Reusable data loading and analysis for the college degrees dashboard."""

from pathlib import Path

import pandas as pd


DATA_FILE = Path(__file__).resolve().with_name("percent-bachelors-degrees-women-usa.csv")

DEGREE_GROUPS = {
    "STEM": [
        "Psychology",
        "Biology",
        "Math and Statistics",
        "Physical Sciences",
        "Computer Science",
        "Engineering",
    ],
    "Liberal arts": [
        "Foreign Languages",
        "English",
        "Communications and Journalism",
        "Art and Performance",
        "Social Sciences and History",
    ],
    "Other": [
        "Health Professions",
        "Public Administration",
        "Education",
        "Agriculture",
        "Business",
        "Architecture",
    ],
}


def load_data(path=DATA_FILE):
    """Load and validate the source CSV before it is used by the dashboard."""
    data = pd.read_csv(path)
    if data.empty or "Year" not in data.columns:
        raise ValueError("The dataset must contain rows and a Year column.")

    degree_columns = [column for column in data.columns if column != "Year"]
    if not degree_columns:
        raise ValueError("The dataset must contain at least one degree field.")

    data["Year"] = pd.to_numeric(data["Year"], errors="raise").astype(int)
    if data["Year"].duplicated().any():
        raise ValueError("The dataset contains duplicate years.")

    data[degree_columns] = data[degree_columns].apply(pd.to_numeric, errors="raise")
    if data[degree_columns].isna().any().any():
        raise ValueError("The dataset contains missing degree percentages.")
    if ((data[degree_columns] < 0) | (data[degree_columns] > 100)).any().any():
        raise ValueError("Degree percentages must be between 0 and 100.")

    return data.sort_values("Year").reset_index(drop=True)


def summarize_fields(data, start_year, end_year):
    """Summarize each degree field's share and change over the selected years."""
    period = data.loc[data["Year"].between(start_year, end_year)].sort_values("Year")
    if period.empty:
        raise ValueError("The selected period does not contain any data.")

    summaries = []
    for field in [column for column in period.columns if column != "Year"]:
        values = period[field]
        start_share = float(values.iloc[0])
        end_share = float(values.iloc[-1])
        near_parity_years = period.loc[values.between(45, 55), "Year"]
        if 45 <= end_share <= 55:
            parity_status = "Near parity"
        elif end_share > 55:
            parity_status = "More women"
        else:
            parity_status = "More men"

        summaries.append(
            {
                "Degree": field,
                "First year": int(period["Year"].iloc[0]),
                "Last year": int(period["Year"].iloc[-1]),
                "Start (%)": start_share,
                "End (%)": end_share,
                "Change (pp)": end_share - start_share,
                "Average (%)": float(values.mean()),
                "Parity status": parity_status,
                "First near-parity year": (
                    int(near_parity_years.iloc[0]) if not near_parity_years.empty else None
                ),
            }
        )

    return pd.DataFrame(summaries)
