"""
utils.py
--------
Pure utility / display functions used across the project.
Concepts: Functions, Loops
"""

import os


# ── Colour codes (ANSI) ───────────────────────
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
RESET  = "\033[0m"


def clear_screen() -> None:
    """Clear terminal screen cross-platform."""
    os.system("cls" if os.name == "nt" else "clear")


def separator(char: str = "─", width: int = 70) -> None:
    """Print a horizontal divider line."""
    print(char * width)


def print_header(title: str) -> None:
    """Print a formatted section header."""
    separator("═")
    print(f"{BOLD}{CYAN}  {title}{RESET}")
    separator("─")


def success(msg: str) -> None:
    print(f"{GREEN}✔  {msg}{RESET}")


def error(msg: str) -> None:
    print(f"{RED}✘  {msg}{RESET}")


def warning(msg: str) -> None:
    print(f"{YELLOW}⚠  {msg}{RESET}")


def info(msg: str) -> None:
    print(f"{CYAN}ℹ  {msg}{RESET}")


def format_currency(amount: float) -> str:
    return f"₹{amount:.2f}"


def print_table(rows: list[dict]) -> None:
    """
    Render a list of dicts as a plain-text table.
    Uses loops to determine column widths and print rows.
    """
    if not rows:
        warning("No data to display.")
        return

    # Collect all column keys from the first row
    headers = list(rows[0].keys())

    # Calculate max width per column using a loop
    col_widths: dict[str, int] = {}
    for header in headers:              # <-- loop over headers
        col_widths[header] = len(str(header))

    for row in rows:                    # <-- loop over rows
        for key, val in row.items():    # <-- nested loop
            col_widths[key] = max(col_widths.get(key, 0), len(str(val)))

    # Build the format string
    fmt_parts = []
    for h in headers:                   # <-- loop
        fmt_parts.append(f"{{:<{col_widths[h]}}}")
    fmt = "  ".join(fmt_parts)

    # Print header row
    header_row = fmt.format(*[h.upper() for h in headers])
    print(f"{BOLD}{header_row}{RESET}")
    separator("-", len(header_row))

    # Print data rows using a loop
    for row in rows:                    # <-- loop
        values = [str(row.get(h, "")) for h in headers]
        print(fmt.format(*values))

    separator()


def get_input(prompt: str, required: bool = True) -> str:
    """
    Prompt the user and return stripped input.
    Loops until a non-empty value is provided if required=True.
    """
    while True:                         # <-- loop
        value = input(f"  {CYAN}{prompt}{RESET}: ").strip()
        if value or not required:
            return value
        warning("This field cannot be empty. Please try again.")


def get_int_input(prompt: str, min_val: int = 1, max_val: int = 99) -> int:
    """Prompt for an integer within [min_val, max_val], looping on bad input."""
    while True:                         # <-- loop
        raw = input(f"  {CYAN}{prompt}{RESET}: ").strip()
        try:
            val = int(raw)
            if min_val <= val <= max_val:
                return val
            warning(f"Please enter a number between {min_val} and {max_val}.")
        except ValueError:
            warning("Invalid input. Please enter a whole number.")


def confirm(prompt: str) -> bool:
    """Ask a yes/no question and return True for 'y'."""
    answer = input(f"  {YELLOW}{prompt} (y/n){RESET}: ").strip().lower()
    return answer == "y"
