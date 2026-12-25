"""InvoicePro - Console Invoice Generator for Small Stores.

Run this file to launch the interactive terminal billing system:
    python main.py
"""

import os

from inventory_manager import InventoryManager
from invoice import DEFAULT_INVOICES_DIR, DEFAULT_TAX_RATE, Invoice
from product import Product


def get_non_empty_string(prompt):
    """Prompt until the user enters a non-empty string."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Input cannot be empty. Please try again.")


def get_positive_float(prompt):
    """Prompt until the user enters a number greater than 0."""
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
        except ValueError:
            print("Please enter a valid number.")
            continue
        if value <= 0:
            print("Value must be greater than 0.")
            continue
        return value


def get_non_negative_int(prompt):
    """Prompt until the user enters a whole number >= 0."""
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print("Please enter a valid whole number.")
            continue
        if value < 0:
            print("Value cannot be negative.")
            continue
        return value


def get_positive_int(prompt):
    """Prompt until the user enters a whole number > 0."""
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print("Please enter a valid whole number.")
            continue
        if value <= 0:
            print("Value must be greater than 0.")
            continue
        return value


def get_tax_rate():
    """Prompt for tax percentage (0-100) with a default of 18%."""
    default_percent = DEFAULT_TAX_RATE * 100
    while True:
        raw = input(f"Enter tax rate % [default {default_percent:.0f}]: ").strip()
        if not raw:
            return DEFAULT_TAX_RATE
        try:
            percent = float(raw)
        except ValueError:
            print("Please enter a valid percentage number.")
            continue
        if percent < 0 or percent > 100:
            print("Tax rate must be between 0 and 100.")
            continue
        return percent / 100.0


def handle_add_product(inventory):
    """Collect product details from the user and add the product."""
    print("\n--- Add New Product ---")
    product_id = get_non_empty_string("Enter Product ID (e.g., P001): ")
    if inventory.get_product(product_id) is not None:
        print(f"Error: Product ID '{product_id}' already exists.")
        return

    name = get_non_empty_string("Enter Product Name: ")
    price = get_positive_float("Enter Unit Price (Rs.): ")
    stock = get_non_negative_int("Enter Initial Stock Quantity: ")

    try:
        product = Product(product_id, name, price, stock)
        inventory.add_product(product)
        print(f"Product '{product.name}' (ID: {product.id}) added and saved.")
    except (ValueError, OSError) as error:
        print(f"Error adding product: {error}")


def handle_update_product(inventory):
    """Update an existing product's name, price, or stock."""
    print("\n--- Update Product ---")
    if not inventory.has_products():
        print("No products available to update. Please add a product first.")
        return

    inventory.view_products()
    product_id = get_non_empty_string("Enter Product ID to update: ")
    product = inventory.get_product(product_id)
    if product is None:
        print(f"Error: Product ID '{product_id}' not found.")
        return

    print("Press Enter to keep the current value.")
    new_name_input = input(f"New Name [{product.name}]: ").strip()
    new_name = new_name_input if new_name_input else None

    new_price = None
    while True:
        raw_price = input(f"New Price [{product.price:.2f}]: ").strip()
        if not raw_price:
            break
        try:
            parsed_price = float(raw_price)
        except ValueError:
            print("Please enter a valid number.")
            continue
        if parsed_price <= 0:
            print("Price must be greater than 0.")
            continue
        new_price = parsed_price
        break

    new_stock = None
    while True:
        raw_stock = input(f"New Stock [{product.stock}]: ").strip()
        if not raw_stock:
            break
        try:
            parsed_stock = int(raw_stock)
        except ValueError:
            print("Please enter a valid whole number.")
            continue
        if parsed_stock < 0:
            print("Stock cannot be negative.")
            continue
        new_stock = parsed_stock
        break

    try:
        updated = inventory.update_product(
            product.id, name=new_name, price=new_price, stock=new_stock
        )
        print(f"Product '{updated.id}' updated and saved.")
    except (ValueError, OSError) as error:
        print(f"Error updating product: {error}")


def handle_create_invoice(inventory, invoices_dir=DEFAULT_INVOICES_DIR):
    """Walk the storekeeper through creating, printing, and saving an invoice."""
    print("\n--- Create New Invoice ---")
    if not inventory.has_products():
        print("Inventory is empty. Please add products before creating an invoice.")
        return

    customer_name = get_non_empty_string("Enter Customer Name: ")
    tax_rate = get_tax_rate()
    invoice = Invoice(customer_name, tax_rate=tax_rate)

    print("\nAdd items to the invoice.")
    print("Type 'done' when finished, or 'cancel' to discard this invoice.")

    while True:
        inventory.view_products()
        choice = input("Enter Product ID (or 'done' / 'cancel'): ").strip()

        if choice.lower() == "cancel":
            invoice.restore_stock()
            print("Invoice cancelled. Reserved stock has been restored.")
            return

        if choice.lower() == "done":
            break

        if not choice:
            print("Please enter a Product ID, 'done', or 'cancel'.")
            continue

        product = inventory.get_product(choice)
        if product is None:
            print(f"Product ID '{choice}' not found. Please try again.")
            continue

        if product.stock <= 0:
            print(f"'{product.name}' is currently out of stock.")
            continue

        quantity = get_positive_int(
            f"Enter quantity for '{product.name}' (available: {product.stock}): "
        )
        try:
            invoice.add_item(product, quantity)
            print(
                f"Added {quantity} x {product.name}. "
                f"Current subtotal: Rs. {invoice.subtotal:.2f}"
            )
        except ValueError as error:
            print(f"Error: {error}")
            continue

        more = input("Add another item? (y/n) [y]: ").strip().lower()
        if more == "n":
            break

    if not invoice.items:
        print("No items were added. Invoice was not created.")
        return

    invoice.print_invoice()

    try:
        saved_path = invoice.save_invoice(invoices_dir=invoices_dir)
        inventory.save_products()
        print(f"Invoice saved to: {saved_path}")
        print("Inventory stock updated in products.json.")
    except OSError as error:
        invoice.restore_stock()
        print(f"Error saving invoice: {error}. Stock changes were reverted.")


def handle_view_saved_invoices(invoices_dir=DEFAULT_INVOICES_DIR):
    """List and optionally display previously saved .txt invoice files."""
    print("\n--- Saved Invoices ---")
    if not os.path.isdir(invoices_dir):
        print("No saved invoices found yet.")
        return

    files = sorted(
        filename for filename in os.listdir(invoices_dir) if filename.endswith(".txt")
    )
    if not files:
        print("No saved invoices found yet.")
        return

    for index, filename in enumerate(files, start=1):
        print(f"{index}. {filename}")

    selection = input(
        "\nEnter invoice number to view (or press Enter to go back): "
    ).strip()
    if not selection:
        return

    try:
        choice_index = int(selection) - 1
        if choice_index < 0 or choice_index >= len(files):
            print("Invalid selection.")
            return
    except ValueError:
        print("Please enter a valid number.")
        return

    file_path = os.path.join(invoices_dir, files[choice_index])
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            print("\n" + file.read())
    except OSError as error:
        print(f"Error reading invoice file: {error}")


def display_menu():
    """Print the main console menu."""
    print("\n" + "=" * 42)
    print("   InvoicePro - Store Billing System")
    print("=" * 42)
    print("1. Add Product")
    print("2. Update Product")
    print("3. View Products")
    print("4. Create New Invoice")
    print("5. View Saved Invoices")
    print("6. Exit")
    print("=" * 42)


def main():
    """Run the main application loop."""
    inventory = InventoryManager()
    print("Welcome to InvoicePro!")

    while True:
        display_menu()
        choice = input("Select an option (1-6): ").strip()

        if choice == "1":
            handle_add_product(inventory)
        elif choice == "2":
            handle_update_product(inventory)
        elif choice == "3":
            inventory.view_products()
        elif choice == "4":
            handle_create_invoice(inventory)
        elif choice == "5":
            handle_view_saved_invoices()
        elif choice == "6":
            try:
                inventory.save_products()
            except OSError as error:
                print(f"Warning: Could not save products on exit: {error}")
            print("Goodbye! All data has been saved.")
            break
        else:
            print("Invalid option. Please choose a number from 1 to 6.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nSession ended. Goodbye!")
