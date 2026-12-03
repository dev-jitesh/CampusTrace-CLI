import json
import os
from datetime import datetime

DATA_FILE = "campus_items.json"


def load_data():
    """Load existing lost and found records from a JSON file."""
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, IOError):
        return []


def save_data(items):
    """Save all records to the JSON file."""
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(items, file, indent=4)


def generate_id(items):
    """Generate a unique sequential ID like CMP-101."""
    if not items:
        return "CMP-101"
    last_num = int(items[-1]["id"].split("-")[1])
    return f"CMP-{last_num + 1}"


def get_valid_input(prompt):
    """Ensure the user does not enter an empty value."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Input cannot be empty. Please try again.")


def report_item(items, report_type):
    """Add a new Lost or Found item record."""
    print(f"\n--- Report {report_type} Item ---")
    name = get_valid_input("Item Name (e.g., Casio Calculator, Blue Bottle): ")
    category = get_valid_input("Category (Electronics / ID Card / Books / Other): ")
    location = get_valid_input(f"Location {report_type} (e.g., Block B Lab 2, Library): ")
    description = get_valid_input("Brief Description (color, brand, unique mark): ")
    reporter = get_valid_input("Your Name & Roll No: ")
    contact = get_valid_input("Phone Number or Campus Email: ")

    new_record = {
        "id": generate_id(items),
        "type": report_type,
        "name": name,
        "category": category,
        "location": location,
        "description": description,
        "reporter": reporter,
        "contact": contact,
        "date_reported": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "status": "Active",
        "claimed_by": "N/A",
    }

    items.append(new_record)
    save_data(items)
    print(f"\n[SUCCESS] Record added! Tracking ID: {new_record['id']}")


def display_table(records, title="CAMPUS LOST & FOUND RECORDS"):
    """Display records in a clean, formatted CLI table."""
    print("\n" + "=" * 95)
    print(f"{title:^95}")
    print("=" * 95)
    if not records:
        print("No records found.")
        print("=" * 95)
        return

    header = (
        f"{'ID':<9} | {'Type':<6} | {'Item Name':<20} | "
        f"{'Category':<13} | {'Location':<18} | {'Status':<10}"
    )
    print(header)
    print("-" * 95)
    for item in records:
        print(
            f"{item['id']:<9} | {item['type']:<6} | {item['name'][:20]:<20} | "
            f"{item['category'][:13]:<13} | {item['location'][:18]:<18} | {item['status']:<10}"
        )
    print("=" * 95)


def search_items(items):
    """Search records by keyword across name, category, or location."""
    keyword = get_valid_input("\nEnter keyword to search (name, category, or location): ").lower()
    matches = [
        item for item in items
        if keyword in item["name"].lower()
        or keyword in item["category"].lower()
        or keyword in item["location"].lower()
    ]
    display_table(matches, title=f"SEARCH RESULTS FOR '{keyword.upper()}'")


def view_item_details(items):
    """Show full details and contact info for a specific Tracking ID."""
    item_id = get_valid_input("\nEnter Tracking ID (e.g., CMP-101): ").upper()
    for item in items:
        if item["id"] == item_id:
            print("\n" + "-" * 50)
            print(f"Tracking ID   : {item['id']} ({item['type']})")
            print(f"Item Name     : {item['name']}")
            print(f"Category      : {item['category']}")
            print(f"Location      : {item['location']}")
            print(f"Description   : {item['description']}")
            print(f"Reported By   : {item['reporter']}")
            print(f"Contact Info  : {item['contact']}")
            print(f"Date Reported : {item['date_reported']}")
            print(f"Status        : {item['status']}")
            print(f"Claimed By    : {item['claimed_by']}")
            print("-" * 50)
            return
    print(f"[ERROR] No item found with ID '{item_id}'.")


def mark_as_resolved(items):
    """Mark an active item as claimed/returned."""
    item_id = get_valid_input("\nEnter Tracking ID to mark as Resolved: ").upper()
    for item in items:
        if item["id"] == item_id:
            if item["status"] == "Resolved":
                print(f"[INFO] Item {item_id} is already marked as Resolved.")
                return
            claimant = get_valid_input("Enter Name & Roll No of person who claimed/received it: ")
            item["status"] = "Resolved"
            item["claimed_by"] = f"{claimant} ({datetime.now().strftime('%Y-%m-%d')})"
            save_data(items)
            print(f"[SUCCESS] {item_id} marked as Resolved!")
            return
    print(f"[ERROR] No item found with ID '{item_id}'.")


def show_statistics(items):
    """Calculate and display campus recovery statistics."""
    total = len(items)
    lost_count = sum(1 for item in items if item["type"] == "Lost")
    found_count = sum(1 for item in items if item["type"] == "Found")
    resolved_count = sum(1 for item in items if item["status"] == "Resolved")
    active_count = total - resolved_count
    recovery_rate = (resolved_count / total * 100) if total > 0 else 0.0

    print("\n" + "=" * 45)
    print(f"{'CAMPUS RECOVERY ANALYTICS':^45}")
    print("=" * 45)
    print(f"Total Logged Reports   : {total}")
    print(f"Lost Item Reports      : {lost_count}")
    print(f"Found Item Reports     : {found_count}")
    print(f"Active (Unclaimed)     : {active_count}")
    print(f"Resolved (Returned)    : {resolved_count}")
    print(f"Campus Recovery Rate   : {recovery_rate:.1f}%")
    print("=" * 45)


def main():
    items = load_data()
    while True:
        print("\n=== CAMPUSTRACE: LOST & FOUND PORTAL ===")
        print("1. Report a Lost Item")
        print("2. Report a Found Item")
        print("3. View All Active Items")
        print("4. View All Records (Active + Resolved)")
        print("5. Search Items by Keyword")
        print("6. View Full Item Details & Contact")
        print("7. Mark Item as Claimed / Resolved")
        print("8. View Campus Recovery Statistics")
        print("9. Exit")

        choice = input("\nSelect an option (1-9): ").strip()

        if choice == "1":
            report_item(items, "Lost")
        elif choice == "2":
            report_item(items, "Found")
        elif choice == "3":
            active = [item for item in items if item["status"] == "Active"]
            display_table(active, "ACTIVE LOST & FOUND ITEMS")
        elif choice == "4":
            display_table(items, "ALL CAMPUS RECORDS")
        elif choice == "5":
            search_items(items)
        elif choice == "6":
            view_item_details(items)
        elif choice == "7":
            mark_as_resolved(items)
        elif choice == "8":
            show_statistics(items)
        elif choice == "9":
            print("Data saved. Exiting CampusTrace. Goodbye!")
            break
        else:
            print("[INVALID] Please enter a number between 1 and 9.")


if __name__ == "__main__":
    main()