"""InventoryManager class for managing store products and JSON persistence."""

import json
import os

from product import Product


DEFAULT_PRODUCTS_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "products.json"
)


class InventoryManager:
    """Handles adding, updating, viewing, saving, and loading products."""

    def __init__(self, filename=DEFAULT_PRODUCTS_FILE):
        """Initialize the inventory manager and load existing products from JSON."""
        self.filename = filename
        self.products = {}
        self.load_products()

    def load_products(self):
        """Load products from the JSON catalog file into memory.

        If the file does not exist yet, inventory starts empty.
        Corrupted files or invalid records are reported without crashing.
        """
        self.products = {}

        if not os.path.exists(self.filename):
            return

        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError:
            print(
                f"Warning: '{self.filename}' contains invalid JSON. "
                "Starting with an empty inventory."
            )
            return
        except OSError as error:
            print(f"Warning: Could not read '{self.filename}': {error}")
            return

        if not isinstance(data, list):
            print(
                f"Warning: '{self.filename}' must contain a list of products. "
                "Starting with an empty inventory."
            )
            return

        skipped = 0
        for record in data:
            try:
                product = Product.from_dict(record)
                self.products[product.id.upper()] = product
            except (ValueError, TypeError):
                skipped += 1

        if skipped > 0:
            print(f"Warning: Skipped {skipped} invalid product record(s) while loading.")

    def save_products(self):
        """Save all products to the JSON catalog file."""
        product_list = [product.to_dict() for product in self.products.values()]
        directory = os.path.dirname(os.path.abspath(self.filename))
        os.makedirs(directory, exist_ok=True)

        with open(self.filename, "w", encoding="utf-8") as file:
            json.dump(product_list, file, indent=4)

    def add_product(self, product):
        """Add a new Product to the inventory and persist to JSON.

        Args:
            product (Product): The product to add.

        Raises:
            TypeError: If product is not a Product instance.
            ValueError: If a product with the same ID already exists.
        """
        if not isinstance(product, Product):
            raise TypeError("product must be an instance of Product.")

        key = product.id.upper()
        if key in self.products:
            raise ValueError(f"Product ID '{product.id}' already exists.")

        self.products[key] = product
        self.save_products()

    def get_product(self, product_id):
        """Find and return a Product by its ID (case-insensitive), or None."""
        return self.products.get(str(product_id).strip().upper())

    def update_product(self, product_id, name=None, price=None, stock=None):
        """Update an existing product's details and save to JSON.

        Only arguments that are not None are updated.
        """
        product = self.get_product(product_id)
        if product is None:
            raise ValueError(f"Product ID '{product_id}' not found.")

        new_name = product.name if name is None else str(name).strip()
        new_price = product.price if price is None else float(price)
        new_stock = product.stock if stock is None else stock

        # Validate updated values using the Product constructor before applying.
        validated = Product(product.id, new_name, new_price, new_stock)
        product.name = validated.name
        product.price = validated.price
        product.stock = validated.stock

        self.save_products()
        return product

    def has_products(self):
        """Return True if at least one product exists in the inventory."""
        return bool(self.products)

    def view_products(self):
        """Display all products in a formatted console table."""
        if not self.products:
            print("\nNo products in inventory yet.\n")
            return

        width = 62
        line = "-" * width
        print("\n" + line)
        print(f"{'ID':<10} {'Product Name':<26} {'Price (Rs.)':>12} {'Stock':>10}")
        print(line)
        for product in self.products.values():
            print(
                f"{product.id:<10} "
                f"{product.name[:25]:<26} "
                f"{product.price:>12.2f} "
                f"{product.stock:>10}"
            )
        print(line + "\n")
