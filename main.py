import csv
import os
import matplotlib.pyplot as plt

FILE_NAME = "parcels.csv"
VALID_STATUSES = ["Booked", "In Transit", "Out for Delivery", "Delivered"]


def load_parcels():
    """Loads parcel records from the CSV file into a list of dictionaries."""
    parcels = []
    if not os.path.exists(FILE_NAME):
        return parcels
    try:
        with open(FILE_NAME, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                row["weight_kg"] = float(row["weight_kg"])
                row["distance_km"] = float(row["distance_km"])
                row["cost_inr"] = float(row["cost_inr"])
                parcels.append(row)
    except Exception as error:
        print(f"Error reading file: {error}")
    return parcels


def save_parcels(parcels):
    """Saves all parcel records back to the CSV file."""
    fieldnames = [
        "tracking_id", "sender", "receiver", "destination",
        "weight_kg", "distance_km", "mode", "cost_inr", "status"
    ]
    with open(FILE_NAME, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(parcels)


def calculate_cost(weight_kg, distance_km, mode):
    """Calculates shipping cost in INR based on weight, distance, and mode."""
    base_charge = 50.0
    weight_charge = weight_kg * 30.0
    distance_charge = distance_km * 0.50
    total = base_charge + weight_charge + distance_charge
    if mode.lower() == "express":
        total += 120.0
    return round(total, 2)


def generate_tracking_id(parcels):
    """Generates a unique sequential Tracking ID like TRK1006."""
    if not parcels:
        return "TRK1001"
    numbers = [int(p["tracking_id"].replace("TRK", "")) for p in parcels]
    return f"TRK{max(numbers) + 1}"


def book_parcel(parcels):
    """Collects user inputs, validates them, and books a new parcel."""
    print("\n--- Book a New Parcel ---")
    sender = input("Sender Name: ").strip()
    receiver = input("Receiver Name: ").strip()
    destination = input("Destination City: ").strip()

    if not sender or not receiver or not destination:
        print("Error: Names and destination city cannot be empty.")
        return

    try:
        weight = float(input("Parcel Weight (kg): "))
        distance = float(input("Delivery Distance (km): "))
        if weight <= 0 or weight > 100:
            print("Error: Weight must be between 0.1 kg and 100 kg.")
            return
        if distance <= 0 or distance > 5000:
            print("Error: Distance must be between 1 km and 5000 km.")
            return
    except ValueError:
        print("Error: Please enter valid numbers for weight and distance.")
        return

    mode = input("Delivery Mode (Standard / Express): ").strip().capitalize()
    if mode not in ["Standard", "Express"]:
        print("Error: Mode must be either 'Standard' or 'Express'.")
        return

    tracking_id = generate_tracking_id(parcels)
    cost = calculate_cost(weight, distance, mode)

    new_parcel = {
        "tracking_id": tracking_id,
        "sender": sender,
        "receiver": receiver,
        "destination": destination,
        "weight_kg": weight,
        "distance_km": distance,
        "mode": mode,
        "cost_inr": cost,
        "status": "Booked"
    }

    parcels.append(new_parcel)
    save_parcels(parcels)
    print(f"\nParcel Booked Successfully! Tracking ID: {tracking_id} | Cost: Rs. {cost}")


def view_all_parcels(parcels):
    """Displays all parcels in a formatted table."""
    if not parcels:
        print("\nNo parcel records found.")
        return

    print("\n" + "=" * 95)
    print(f"{'ID':<10}{'Sender':<18}{'Receiver':<18}{'City':<12}{'Wt(kg)':<9}{'Mode':<10}{'Cost(Rs)':<10}{'Status'}")
    print("=" * 95)
    for p in parcels:
        print(
            f"{p['tracking_id']:<10}{p['sender']:<18}{p['receiver']:<18}"
            f"{p['destination']:<12}{p['weight_kg']:<9}{p['mode']:<10}"
            f"{p['cost_inr']:<10}{p['status']}"
        )
    print("=" * 95)


def track_parcel(parcels):
    """Searches and displays details of a parcel by Tracking ID."""
    tid = input("\nEnter Tracking ID (e.g., TRK1001): ").strip().upper()
    for p in parcels:
        if p["tracking_id"] == tid:
            print("\n--- Parcel Details ---")
            for key, value in p.items():
                print(f"{key.replace('_', ' ').title()}: {value}")
            return
    print(f"Error: Tracking ID '{tid}' not found.")


def update_parcel_status(parcels):
    """Updates the delivery status of an existing parcel."""
    tid = input("\nEnter Tracking ID to update: ").strip().upper()
    for p in parcels:
        if p["tracking_id"] == tid:
            print(f"Current Status: {p['status']}")
            print("Available Statuses: 1. Booked | 2. In Transit | 3. Out for Delivery | 4. Delivered")
            choice = input("Select new status (1-4): ").strip()
            if choice in ["1", "2", "3", "4"]:
                p["status"] = VALID_STATUSES[int(choice) - 1]
                save_parcels(parcels)
                print(f"Status updated to '{p['status']}' for {tid}.")
            else:
                print("Error: Invalid choice. Enter a number from 1 to 4.")
            return
    print(f"Error: Tracking ID '{tid}' not found.")


def generate_summary_and_chart(parcels):
    """Computes summary statistics and saves a bar chart of parcel statuses."""
    if not parcels:
        print("\nNo data available for analysis.")
        return

    total_parcels = len(parcels)
    total_revenue = sum(p["cost_inr"] for p in parcels)
    avg_weight = round(sum(p["weight_kg"] for p in parcels) / total_parcels, 2)

    status_counts = {status: 0 for status in VALID_STATUSES}
    for p in parcels:
        if p["status"] in status_counts:
            status_counts[p["status"]] += 1

    print("\n--- Courier Analytics Summary ---")
    print(f"Total Parcels : {total_parcels}")
    print(f"Total Revenue : Rs. {total_revenue:.2f}")
    print(f"Average Weight: {avg_weight} kg")
    for status, count in status_counts.items():
        print(f"  - {status}: {count}")

    plt.figure(figsize=(8, 5))
    bars = plt.bar(status_counts.keys(), status_counts.values(), color=["#4A90E2", "#F5A623", "#7ED321", "#50E3C2"])
    plt.title("Courier Parcels by Delivery Status")
    plt.xlabel("Delivery Status")
    plt.ylabel("Number of Parcels")
    plt.grid(axis="y", linestyle="--", alpha=0.5)

    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2, height + 0.05, str(int(height)), ha="center")

    chart_file = "parcel_status_chart.png"
    plt.tight_layout()
    plt.savefig(chart_file)
    print(f"Chart saved successfully as '{chart_file}'.")
    plt.show()


def main():
    parcels = load_parcels()
    while True:
        print("\n=== COURIER PARCEL TRACKING SIMULATOR ===")
        print("1. Book New Parcel")
        print("2. View All Parcels")
        print("3. Track Parcel by ID")
        print("4. Update Parcel Status")
        print("5. Generate Summary & Status Chart")
        print("6. Exit")

        choice = input("Enter your choice (1-6): ").strip()

        if choice == "1":
            book_parcel(parcels)
        elif choice == "2":
            view_all_parcels(parcels)
        elif choice == "3":
            track_parcel(parcels)
        elif choice == "4":
            update_parcel_status(parcels)
        elif choice == "5":
            generate_summary_and_chart(parcels)
        elif choice == "6":
            print("Exiting Courier Parcel Tracking Simulator. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number between 1 and 6.")


if __name__ == "__main__":
    main()