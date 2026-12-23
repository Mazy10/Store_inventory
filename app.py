def menu():
    print("\nStore Inventory")
    print("[v] View details of a single product")
    print("[n] Add a new product")
    print("[a] View an analysis")
    print("[b] Back up the entire database")

    while True:
        choice = input("Enter v, n, a or b: ").strip().lower()
        if choice in ("v", "n", "a", "b"):
            return choice
        print("Invalid choice. Please try again.")


if __name__ == "__main__":
    choice = menu()