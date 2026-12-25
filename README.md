# InvoicePro – Console Invoice Generator for Small Stores

InvoicePro is a terminal-based billing and inventory management application written in pure Python using Object-Oriented Programming (OOP) and file I/O. It helps small storekeepers manage products, create customer invoices, calculate subtotal/tax/totals, print structured receipts, and persist both products and invoices locally.

## Features

- **Manage Products**
  - Add new products with ID, name, unit price, and initial stock.
  - Update an existing product's name, price, or stock (press Enter to keep current values).
  - View the full product catalog in a formatted console table.
  - Automatically save and load products from `products.json`.
- **Create & Print Invoices**
  - Create invoices for customers with a configurable tax rate (defaults to `18%`).
  - Add multiple products and quantities to a single invoice (duplicate items are merged cleanly).
  - Validate product IDs, quantities, and available stock; cancel an invoice safely to restore reserved stock.
  - Calculate subtotal, tax, and grand total using a loop over line items.
  - Print structured receipts containing store name, invoice ID, date/time, customer name, itemized table, and totals.
- **Save & Revisit Invoices**
  - Save each invoice as a separate `.txt` file inside the `invoices/` folder.
  - List and view previously saved `.txt` invoices from the console menu.
- **Validation & Error Handling**
  - Input validation for empty strings, non-numeric entries, negative prices/stocks, and invalid quantities.
  - Exception handling for missing/corrupted JSON files and file I/O errors.
  - Safe exit handling on `KeyboardInterrupt` / `EOFError`.

## Project Structure

```text
InvoicePro/
├── product.py            # Product class (attributes, update_stock, to_dict, from_dict)
├── invoice_item.py       # InvoiceItem class (product, quantity, total_price)
├── invoice.py            # Invoice class (add_item, calculate_total, print_invoice, save_invoice)
├── inventory_manager.py  # InventoryManager class (add/update/view/load/save products.json)
├── main.py               # Interactive console menu and input validation helpers
├── README.md             # Project documentation
├── products.json         # Created automatically when products are saved
└── invoices/             # Created automatically to store saved .txt invoice receipts
```

## Class Design Overview

1. **`Product` (`product.py`)**
   - Attributes: `id`, `name`, `price`, `stock`
   - Methods: `update_stock(quantity_change)`, `to_dict()`, `from_dict(data)`
2. **`InvoiceItem` (`invoice_item.py`)**
   - Attributes: `product`, `quantity`, `total_price`
   - Methods: `add_quantity(extra_quantity)`
3. **`Invoice` (`invoice.py`)**
   - Attributes: `invoice_id`, `date`, `store_name`, `customer_name`, `items`, `tax_rate`, `subtotal`, `tax`, `total`
   - Methods: `add_item(product, quantity)`, `restore_stock()`, `calculate_total()`, `format_invoice()`, `print_invoice()`, `save_invoice(invoices_dir)`
4. **`InventoryManager` (`inventory_manager.py`)**
   - Attributes: `filename`, `products` (dictionary keyed by uppercase product ID)
   - Methods: `load_products()`, `save_products()`, `add_product(product)`, `get_product(product_id)`, `update_product(...)`, `has_products()`, `view_products()`

## Setup & Requirements

- **Python**: Version 3.8 or higher (no external libraries required; uses only Python standard library modules: `json`, `os`, `re`, `datetime`).

## How to Run

1. Open a terminal and navigate to the project folder:
   ```bash
   cd path/to/InvoicePro
   ```
2. Start the application:
   ```bash
   python main.py
   ```
3. Follow the on-screen menu options:
   - `1` — Add Product
   - `2` — Update Product
   - `3` — View Products
   - `4` — Create New Invoice
   - `5` — View Saved Invoices
   - `6` — Exit

## Sample Invoice Output

```text
==============================================================
                   InvoicePro General Store
                         TAX INVOICE
==============================================================
Invoice ID : INV-20261225-170120
Date       : 2026-12-25 17:01:20
Customer   : Asha Verma
--------------------------------------------------------------
ID       Item                     Qty      Price        Total
--------------------------------------------------------------
P001     Basmati Rice 1kg           2     120.00       240.00
P002     Cooking Oil 1L             1     165.00       165.00
--------------------------------------------------------------
Subtotal                                     Rs.       405.00
Tax (18.0%)                                  Rs.        72.90
--------------------------------------------------------------
GRAND TOTAL                                  Rs.       477.90
==============================================================
               Thank you for shopping with us!
==============================================================
```

## Data Persistence

- **Product catalog**: Stored in `products.json` as a list of product dictionaries (`id`, `name`, `price`, `stock`). Changes from adding products, updating products, or finalizing an invoice are saved immediately and reloaded automatically on the next run.
- **Invoices**: Each completed invoice is written to a separate UTF-8 `.txt` file in `invoices/` named `INV-YYYYMMDD-HHMMSS_<CustomerName>.txt` (with a numeric suffix if two invoices are saved in the same second).
