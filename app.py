import csv
from models import session, Product, Brand
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from sqlalchemy import func
from pathlib import Path


def menu():
    print("\nStore Inventory")
    print("[v] View details of a single product")
    print("[n] Add a new product")
    print("[a] View an analysis")
    print("[b] Back up the entire database")
    print("[q] Quit")

    while True:
        choice = input("Enter v, n, a, b or q: ").strip().lower()

        if choice in ("v", "n", "a", "b", "q"):
            return choice

        print("Invalid choice. Please try again.")


def view_product():
    products = session.query(Product).all()

    if not products:
        print("There are no products in the database.")
        return

    print("\nAvailable Products:")

    for product in products:
        print(f"{product.product_id} - {product.product_name}")

    while True:
        try:
            product_id = int(input("\nEnter a product ID: "))

            product = session.get(Product, product_id)

            if product:
                break

            print("Product ID does not exist. Please try again.")

        except ValueError:
            print("Please enter a valid number.")

    while True:
        print(f"""
        Product ID: {product.product_id}
        Product Name: {product.product_name}
        Product Quantity: {product.product_quantity}
        Product Price: ${product.product_price / 100:.2f}
        Date Updated: {product.date_updated}
        Brand Name: {product.brand.brand_name}
        """)

        print("[e] Edit product")
        print("[d] Delete product")
        print("[m] Return to main menu")

        choice = input("Enter e, d or m: ").strip().lower()

        if choice == "e":
            edit_product(product)

        elif choice == "d":
            if delete_product(product):
                return

        elif choice == "m":
            return

        else:
            print("Invalid choice. Please try again.")


def edit_product(product):
    print("\nEdit Product")
    print("Press Enter to keep the current value.")

    # Edit product name
    name = input(f"Product name [{product.product_name}]: ").strip()

    if name:
        product.product_name = name

    # Edit product quantity
    while True:
        try:
            quantity = input(
                f"Quantity [{product.product_quantity}]: "
            ).strip()

            if not quantity:
                break

            quantity = int(quantity)

            if quantity >= 0:
                product.product_quantity = quantity
                break

            print("Quantity cannot be negative.")

        except ValueError:
            print("Please enter a valid whole number.")

    # Edit product price
    while True:
        try:
            price = input(
                f"Price [${product.product_price / 100:.2f}]: "
            ).strip()

            if not price:
                break

            price = Decimal(price.removeprefix("$"))

            if not price.is_finite() or price < 0:
                print("Please enter a valid non-negative price.")
                continue

            if price != price.quantize(Decimal("0.01")):
                print("Price cannot have more than two decimal places.")
                continue

            product.product_price = int(price * 100)
            break

        except InvalidOperation:
            print("Please enter a valid price, e.g. 2.99.")

    # Display available brands
    brands = session.query(Brand).all()

    print("\nAvailable Brands:")

    for brand in brands:
        print(f"{brand.brand_id} - {brand.brand_name}")

    # Edit brand
    while True:
        try:
            brand_id = input(
                f"Brand ID [{product.brand_id}]: "
            ).strip()

            if not brand_id:
                break

            brand_id = int(brand_id)
            brand = session.get(Brand, brand_id)

            if brand:
                product.brand_id = brand_id
                break

            print("Brand ID does not exist. Please try again.")

        except ValueError:
            print("Please enter a valid number.")

    # Update date and save changes
    product.date_updated = date.today()
    session.commit()

    print("\nProduct updated successfully!")

def delete_product(product):
    print("\nDelete a Product")

    # Display product details
    print("\nProduct to delete:")
    print(product)

    # Confirm deletion
    while True:
        confirmation = input(
            "\nAre you sure you want to delete this product? (y/n): "
        ).strip().lower()

        if confirmation == "y":
            # Delete product from database
            session.delete(product)
            session.commit()

            print("\nProduct deleted successfully!")
            break

        elif confirmation == "n":
            print("\nDeletion cancelled.")
            break

        else:
            print("Please enter 'y' or 'n'.")


def add_product():
    print("\nAdd a New Product")

    # Get product name
    while True:
        product_name = input("Enter product name: ").strip()

        if product_name:
            break

        print("Product name cannot be empty.")

    # Get product quantity
    while True:
        try:
            product_quantity = int(input("Enter product quantity: "))

            if product_quantity >= 0:
                break

            print("Quantity cannot be negative.")

        except ValueError:
            print("Please enter a valid whole number.")

    # Get product price and convert to cents
    while True:
        try:
            price = input("Enter product price: ").strip()
            price = Decimal(price.removeprefix("$"))

            if not price.is_finite() or price < 0:
                print("Please enter a valid non-negative price.")
                continue

            if price != price.quantize(Decimal("0.01")):
                print("Price cannot have more than two decimal places.")
                continue

            product_price = int(price * 100)
            break

        except InvalidOperation:
            print("Please enter a valid price, e.g. 2.99.")

    # Display available brands
    brands = session.query(Brand).all()

    if not brands:
        print("There are no brands in the database.")
        return

    print("\nAvailable Brands:")

    for brand in brands:
        print(f"{brand.brand_id} - {brand.brand_name}")

    # Get brand ID
    while True:
        try:
            brand_id = int(input("\nEnter brand ID: "))

            brand = session.get(Brand, brand_id)

            if brand:
                break

            print("Brand ID does not exist. Please try again.")

        except ValueError:
            print("Please enter a valid number.")

    # Create new product
    new_product = Product(
        product_name=product_name,
        product_quantity=product_quantity,
        product_price=product_price,
        date_updated=date.today(),
        brand_id=brand_id
    )

    # Save product to database
    session.add(new_product)
    session.commit()

    print("\nProduct added successfully!")
    print(new_product)


def analysis():
    print("\nInventory Analysis")

    # Get the most expensive product
    most_expensive = session.query(Product).order_by(
        Product.product_price.desc()
    ).first()

    if not most_expensive:
        print("There are no products in the database.")
        return

    # Get the least expensive product
    least_expensive = session.query(Product).order_by(
        Product.product_price.asc()
    ).first()

    # Get the brand with the most products
    most_products = session.query(
        Brand.brand_name,
        func.count(Product.product_id)
    ).join(Product).group_by(Brand.brand_id, Brand.brand_name).order_by(
        func.count(Product.product_id).desc()
    ).first()

    # Display results
    print("\nMost expensive product:")
    print(f"{most_expensive.product_name} - ${most_expensive.product_price / 100:.2f}")

    print("\nLeast expensive product:")
    print(f"{least_expensive.product_name} - ${least_expensive.product_price / 100:.2f}")

    if most_products:
        print("\nBrand with the most products:")
        print(f"{most_products[0]} - {most_products[1]} products")   


def backup():
    print("\nBacking up database...")

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")
    folder = Path(__file__).resolve().parent

    products = session.query(Product).all()
    brands = session.query(Brand).all()

    # Back up products
    with open(folder / f"products_backup_{timestamp}.csv",
              "w", newline="", encoding="utf-8") as csvfile:

        writer = csv.writer(csvfile)

        writer.writerow([
            "product_id",
            "product_name",
            "product_quantity",
            "product_price",
            "date_updated",
            "brand_id"
        ])

        for product in products:
            writer.writerow([
                product.product_id,
                product.product_name,
                product.product_quantity,
                product.product_price,
                product.date_updated,
                product.brand_id
            ])

    # Back up brands
    with open(folder / f"brands_backup_{timestamp}.csv",
              "w", newline="", encoding="utf-8") as csvfile:

        writer = csv.writer(csvfile)

        writer.writerow([
            "brand_id",
            "brand_name"
        ])

        for brand in brands:
            writer.writerow([
                brand.brand_id,
                brand.brand_name
            ])

    print("\nDatabase backed up successfully!")
    print(f"Products backed up: {len(products)}")
    print(f"Brands backed up: {len(brands)}")


if __name__ == "__main__":
    while True:
        choice = menu()

        if choice == "v":
            view_product()

        elif choice == "n":
            add_product()

        elif choice == "a":
            analysis()

        elif choice == "b":
            backup()

        elif choice == "q":
            print("Goodbye!")
            break
        