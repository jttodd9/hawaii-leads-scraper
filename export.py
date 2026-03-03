"""
export.py — Save leads to a formatted Excel spreadsheet.
"""

import pandas as pd
from config import OUTPUT_FILE


COLUMNS = [
    "Business Name",
    "Category",
    "Address",
    "Phone",
    "Website",
    "Email",
    "Island",
]


def save_to_excel(leads: list[dict], filepath: str = OUTPUT_FILE) -> str:
    """
    Write leads to an Excel file with formatting.

    Args:
        leads:    list of lead dicts
        filepath: output .xlsx path (default from config)

    Returns:
        The filepath that was written.
    """
    df = pd.DataFrame(leads, columns=COLUMNS)

    # Sort by category then business name
    df.sort_values(by=["Category", "Business Name"], inplace=True, ignore_index=True)

    # Remove exact duplicates
    df.drop_duplicates(subset=["Business Name", "Address"], keep="first", inplace=True)

    with pd.ExcelWriter(filepath, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Leads")

        # Auto-fit column widths
        worksheet = writer.sheets["Leads"]
        for i, col in enumerate(df.columns):
            max_len = max(
                df[col].astype(str).map(len).max(),
                len(col),
            ) + 2  # padding
            # Cap at 50 characters wide
            worksheet.column_dimensions[chr(65 + i)].width = min(max_len, 50)

        # Freeze the header row
        worksheet.freeze_panes = "A2"

    print(f"\n[SAVE]  Saved {len(df)} leads to {filepath}")
    return filepath


# ── Quick test ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    sample = [
        {
            "Business Name": "Aloha PT",
            "Category": "physical therapy",
            "Address": "123 Kalakaua Ave, Honolulu, HI",
            "Phone": "(808) 555-0101",
            "Website": "https://alohpt.example.com",
            "Email": "info@alohpt.example.com",
            "Island": "Oahu",
        },
        {
            "Business Name": "Poke Palace",
            "Category": "restaurant",
            "Address": "456 King St, Honolulu, HI",
            "Phone": "(808) 555-0202",
            "Website": "https://pokepalace.example.com",
            "Email": "",
            "Island": "Oahu",
        },
    ]
    save_to_excel(sample, "test_leads.xlsx")
