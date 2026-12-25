"""InvoiceItem model representing a single line item on an invoice."""

from product import Product


class InvoiceItem:
    """Links a Product with a purchased quantity and its line total price."""

    def __init__(self, product, quantity):
        """Initialize an InvoiceItem.

        Args:
            product (Product): The product being purchased.
            quantity (int): Number of units purchased (must be greater than 0).
        """
        if not isinstance(product, Product):
            raise TypeError("product must be an instance of Product.")
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Quantity must be a positive whole number.")

        self.product = product
        self.quantity = quantity
        self.total_price = round(self.product.price * self.quantity, 2)

    def add_quantity(self, extra_quantity):
        """Increase item quantity and recalculate total_price."""
        if (
            isinstance(extra_quantity, bool)
            or not isinstance(extra_quantity, int)
            or extra_quantity <= 0
        ):
            raise ValueError("Additional quantity must be a positive whole number.")

        self.quantity += extra_quantity
        self.total_price = round(self.product.price * self.quantity, 2)

    def __str__(self):
        """Return a formatted line-item representation."""
        return (
            f"{self.product.id:<8} {self.product.name[:22]:<22} "
            f"{self.quantity:>5} {self.product.price:>10.2f} {self.total_price:>12.2f}"
        )
