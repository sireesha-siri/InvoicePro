"""Invoice model for building, calculating, displaying, and saving bills."""

import os
import re
from datetime import datetime

from invoice_item import InvoiceItem


DEFAULT_STORE_NAME = "InvoicePro General Store"
DEFAULT_TAX_RATE = 0.18  # 18% GST
DEFAULT_INVOICES_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "invoices"
)


class Invoice:
    """Represents a customer invoice containing one or more InvoiceItem objects."""

    def __init__(
        self,
        customer_name,
        tax_rate=DEFAULT_TAX_RATE,
        store_name=DEFAULT_STORE_NAME,
    ):
        """Initialize a new Invoice.

        Args:
            customer_name (str): Name of the customer.
            tax_rate (float): Tax rate as a decimal (e.g., 0.18 for 18%).
            store_name (str): Store title printed at the top of the receipt.
        """
        customer_name = str(customer_name).strip()
        if not customer_name:
            raise ValueError("Customer name cannot be empty.")

        tax_rate = float(tax_rate)
        if tax_rate < 0 or tax_rate > 1:
            raise ValueError("Tax rate must be between 0.0 and 1.0 (0% to 100%).")

        now = datetime.now()
        self.invoice_id = f"INV-{now.strftime('%Y%m%d-%H%M%S')}"
        self.date = now.strftime("%Y-%m-%d %H:%M:%S")
        self.store_name = store_name
        self.customer_name = customer_name
        self.items = []
        self.tax_rate = tax_rate
        self.subtotal = 0.0
        self.tax = 0.0
        self.total = 0.0

    def add_item(self, product, quantity):
        """Add a product and quantity to the invoice and reserve its stock.

        If the product is already on the invoice, its quantity is merged.

        Args:
            product (Product): Product to add.
            quantity (int): Units to purchase (must be positive and in stock).
        """
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Quantity must be a positive whole number.")

        if quantity > product.stock:
            raise ValueError(
                f"Insufficient stock for '{product.name}'. "
                f"Available: {product.stock}, requested: {quantity}."
            )

        # Deduct stock immediately so later additions cannot oversell.
        product.update_stock(-quantity)

        for item in self.items:
            if item.product.id == product.id:
                item.add_quantity(quantity)
                self.calculate_total()
                return item

        new_item = InvoiceItem(product, quantity)
        self.items.append(new_item)
        self.calculate_total()
        return new_item

    def restore_stock(self):
        """Return reserved item quantities back to inventory if cancelled."""
        for item in self.items:
            item.product.update_stock(item.quantity)
        self.items.clear()
        self.calculate_total()

    def calculate_total(self):
        """Calculate subtotal, tax, and grand total using a loop over items.

        Returns:
            tuple[float, float, float]: (subtotal, tax, total)
        """
        subtotal = 0.0
        for item in self.items:
            subtotal += item.total_price

        self.subtotal = round(subtotal, 2)
        self.tax = round(self.subtotal * self.tax_rate, 2)
        self.total = round(self.subtotal + self.tax, 2)
        return self.subtotal, self.tax, self.total

    def format_invoice(self):
        """Build the formatted, printable invoice receipt as a string."""
        self.calculate_total()
        width = 62
        line = "=" * width
        divider = "-" * width
        tax_percent = self.tax_rate * 100

        lines = [
            line,
            self.store_name.center(width),
            "TAX INVOICE".center(width),
            line,
            f"Invoice ID : {self.invoice_id}",
            f"Date       : {self.date}",
            f"Customer   : {self.customer_name}",
            divider,
            f"{'ID':<8} {'Item':<22} {'Qty':>5} {'Price':>10} {'Total':>12}",
            divider,
        ]

        if not self.items:
            lines.append("No items added.".center(width))
        else:
            for item in self.items:
                lines.append(
                    f"{item.product.id:<8} "
                    f"{item.product.name[:22]:<22} "
                    f"{item.quantity:>5} "
                    f"{item.product.price:>10.2f} "
                    f"{item.total_price:>12.2f}"
                )

        lines.extend(
            [
                divider,
                f"{'Subtotal':<44} Rs. {self.subtotal:>12.2f}",
                f"{f'Tax ({tax_percent:.1f}%)':<44} Rs. {self.tax:>12.2f}",
                divider,
                f"{'GRAND TOTAL':<44} Rs. {self.total:>12.2f}",
                line,
                "Thank you for shopping with us!".center(width),
                line,
            ]
        )
        return "\n".join(lines)

    def print_invoice(self):
        """Print the formatted invoice receipt to the console."""
        print("\n" + self.format_invoice() + "\n")

    def save_invoice(self, invoices_dir=DEFAULT_INVOICES_DIR):
        """Save the formatted invoice as a separate .txt file.

        Args:
            invoices_dir (str): Folder where invoice files are stored.

        Returns:
            str: Full path of the saved invoice file.
        """
        os.makedirs(invoices_dir, exist_ok=True)

        safe_customer = re.sub(r"[^A-Za-z0-9]+", "_", self.customer_name).strip("_")
        if not safe_customer:
            safe_customer = "customer"

        base_name = f"{self.invoice_id}_{safe_customer}"
        file_path = os.path.join(invoices_dir, f"{base_name}.txt")

        # Ensure multiple invoices created in the same second never overwrite each other.
        counter = 1
        while os.path.exists(file_path):
            file_path = os.path.join(invoices_dir, f"{base_name}_{counter}.txt")
            counter += 1

        content = self.format_invoice()
        with open(file_path, "w", encoding="utf-8") as file:
            file.write(content + "\n")

        return file_path
