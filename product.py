"""Product model for the InvoicePro console billing application."""


class Product:
    """Represents a single product in the store inventory."""

    def __init__(self, product_id, name, price, stock):
        """Initialize a Product with validated attributes.

        Args:
            product_id (str): Unique product identifier (e.g., 'P001').
            name (str): Product name.
            price (float): Unit price (must be greater than 0).
            stock (int): Available stock quantity (must be 0 or greater).
        """
        product_id = str(product_id).strip()
        name = str(name).strip()

        if not product_id:
            raise ValueError("Product ID cannot be empty.")
        if not name:
            raise ValueError("Product name cannot be empty.")

        price = float(price)
        if price <= 0:
            raise ValueError("Product price must be greater than 0.")

        if isinstance(stock, bool) or int(stock) != float(stock):
            raise ValueError("Product stock must be a whole number.")
        stock = int(stock)
        if stock < 0:
            raise ValueError("Product stock cannot be negative.")

        self.id = product_id
        self.name = name
        self.price = round(price, 2)
        self.stock = stock

    def update_stock(self, quantity_change):
        """Adjust product stock by a positive or negative whole number.

        Args:
            quantity_change (int): Amount to add (positive) or subtract (negative).

        Raises:
            ValueError: If quantity_change is not a whole number or makes stock negative.
        """
        if isinstance(quantity_change, bool) or not isinstance(quantity_change, int):
            raise ValueError("Stock change must be a whole number.")

        new_stock = self.stock + quantity_change
        if new_stock < 0:
            raise ValueError(
                f"Insufficient stock for '{self.name}'. "
                f"Available: {self.stock}, requested deduction: {abs(quantity_change)}."
            )
        self.stock = new_stock

    def to_dict(self):
        """Convert the Product instance into a JSON-serializable dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "price": self.price,
            "stock": self.stock,
        }

    @classmethod
    def from_dict(cls, data):
        """Create a Product instance from a dictionary.

        Args:
            data (dict): Dictionary containing 'id', 'name', 'price', and 'stock'.

        Returns:
            Product: Reconstructed Product object.
        """
        if not isinstance(data, dict):
            raise ValueError("Product data must be a dictionary.")

        required_keys = ("id", "name", "price", "stock")
        for key in required_keys:
            if key not in data:
                raise ValueError(f"Missing required product field: '{key}'.")

        return cls(
            product_id=data["id"],
            name=data["name"],
            price=data["price"],
            stock=data["stock"],
        )

    def __str__(self):
        """Return a readable single-line summary of the product."""
        return (
            f"{self.id:<10} | {self.name:<25} | "
            f"Rs. {self.price:>9.2f} | Stock: {self.stock}"
        )
