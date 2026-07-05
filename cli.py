import json
import requests

API_URL = "http://127.0.0.1:5000"


def print_menu():
    print("\nInventory Management CLI")
    print("1. View all inventory")
    print("2. View item by ID")
    print("3. Add new item")
    print("4. Update item")
    print("5. Delete item")
    print("6. Find product from OpenFoodFacts")
    print("7. Exit")


def view_all_inventory():
    response = requests.get(f"{API_URL}/inventory")
    if response.ok:
        data = response.json()
        print(json.dumps(data, indent=2))
    else:
        print(f"Error: {response.status_code}")


def view_item():
    item_id = input("Enter item ID: ").strip()
    if not item_id.isdigit():
        print("Invalid ID")
        return

    response = requests.get(f"{API_URL}/inventory/{item_id}")
    if response.ok:
        print(json.dumps(response.json(), indent=2))
    else:
        print(f"Error: {response.status_code} - {response.text}")


def parse_float(value):
    try:
        return float(value)
    except ValueError:
        return None


def parse_int(value):
    try:
        return int(value)
    except ValueError:
        return None


def add_item():
    barcode = input("Barcode (optional): ").strip()
    product_name = input("Product name (optional): ").strip()
    quantity = input("Quantity (default 1): ").strip() or "1"
    price = input("Price (default 0.0): ").strip() or "0.0"
    stock = input("Stock count (default 0): ").strip() or "0"

    parsed_price = parse_float(price)
    parsed_stock = parse_int(stock)
    if parsed_price is None:
        print("Invalid price entered.")
        return
    if parsed_stock is None:
        print("Invalid stock count entered.")
        return

    payload = {
        "barcode": barcode,
        "product_name": product_name,
        "quantity": quantity,
        "price": parsed_price,
        "stock": parsed_stock
    }

    response = requests.post(f"{API_URL}/inventory", json=payload)
    if response.ok:
        print("Item added:")
        print(json.dumps(response.json(), indent=2))
    else:
        print(f"Error: {response.status_code} - {response.text}")


def update_item():
    item_id = input("Enter item ID to update: ").strip()
    if not item_id.isdigit():
        print("Invalid ID")
        return

    payload = {}
    if input("Update name? (y/n): ").strip().lower() == "y":
        payload["product_name"] = input("New product name: ").strip()
    if input("Update price? (y/n): ").strip().lower() == "y":
        parsed_price = parse_float(input("New price: ").strip())
        if parsed_price is None:
            print("Invalid price entered.")
            return
        payload["price"] = parsed_price
    if input("Update stock? (y/n): ").strip().lower() == "y":
        parsed_stock = parse_int(input("New stock count: ").strip())
        if parsed_stock is None:
            print("Invalid stock count entered.")
            return
        payload["stock"] = parsed_stock
    if input("Update quantity? (y/n): ").strip().lower() == "y":
        payload["quantity"] = input("New quantity: ").strip()

    if not payload:
        print("No changes provided.")
        return

    response = requests.patch(f"{API_URL}/inventory/{item_id}", json=payload)
    if response.ok:
        print("Item updated:")
        print(json.dumps(response.json(), indent=2))
    else:
        print(f"Error: {response.status_code} - {response.text}")


def delete_item():
    item_id = input("Enter item ID to delete: ").strip()
    if not item_id.isdigit():
        print("Invalid ID")
        return

    response = requests.delete(f"{API_URL}/inventory/{item_id}")
    if response.ok:
        print(response.json().get("message", "Deleted"))
    else:
        print(f"Error: {response.status_code} - {response.text}")


def fetch_product():
    choice = input("Search by barcode or name? (b/n): ").strip().lower()
    params = {}
    if choice == "b":
        params["barcode"] = input("Enter barcode: ").strip()
    else:
        params["name"] = input("Enter product name: ").strip()

    if not params.get("barcode") and not params.get("name"):
        print("Search terms are required")
        return

    response = requests.get(f"{API_URL}/inventory/fetch", params=params)
    if response.ok:
        print(json.dumps(response.json(), indent=2))
    else:
        print(f"Error: {response.status_code} - {response.text}")


def main():
    while True:
        print_menu()
        choice = input("Choose an option: ").strip()

        if choice == "1":
            view_all_inventory()
        elif choice == "2":
            view_item()
        elif choice == "3":
            add_item()
        elif choice == "4":
            update_item()
        elif choice == "5":
            delete_item()
        elif choice == "6":
            fetch_product()
        elif choice == "7":
            print("Goodbye")
            break
        else:
            print("Invalid option. Please choose again.")


if __name__ == "__main__":
    main()
