import functions as fn


def register_menu():

    print("\n--- New User Registration ---")
    user_id = input("Enter a User ID (3-20 letters/digits/underscore): ").strip()
    ic_number = input("Enter your 12-digit IC number (no dashes): ").strip()
    success, message = fn.register_user(user_id, ic_number)
    print(message)
    if success:
        print("Your password is the last four digits of your IC number.")


def login_menu():

    print("\n--- Login ---")
    attempts = 3
    while attempts > 0:
        user_id = input("User ID: ").strip()
        password = input("Password (last 4 digits of IC): ").strip()
        if fn.authenticate_user(user_id, password):
            print(f"Login successful. Welcome, {user_id}!")
            return user_id
        attempts -= 1
        print(f"Incorrect User ID or password. Attempts left: {attempts}")
    print("Too many failed attempts. Returning to the main menu.")
    return None


def calculate_menu(user_id):

    print("\n--- Calculate Income Tax (YA 2026) ---")
    annual_income = fn.get_amount_input("Enter annual income (RM): ")
    total_relief = fn.get_amount_input(
        "Enter total eligible tax relief (RM, include RM9,000 individual relief if applicable): "
    )

    results = fn.calculate_tax(annual_income, total_relief)           # list of results
    record_list = fn.build_record_list(user_id, "N/A", annual_income, total_relief, results)
    record_dict = fn.record_list_to_dict(record_list)                 # list -> dictionary
    fn.display_result(record_dict)

    choice = input("Save this record? (y/n): ").strip().lower()
    if choice == "y":
        if fn.save_tax_records([record_dict]):                         # dictionary -> DataFrame -> CSV
            print(f"Record saved to {fn.TAX_RECORDS_FILE}.")
    else:
        print("Record not saved.")


def user_menu(user_id):

    while True:
        print(f"\n===== TAX MENU (User: {user_id}) =====")
        print("1. Calculate income tax")
        print("2. Run the five tax calculation test cases (T01-T05)")
        print("3. View my saved tax records")
        print("4. View all saved tax records")
        print("5. Logout")
        choice = input("Select an option (1-5): ").strip()

        if choice == "1":
            calculate_menu(user_id)
        elif choice == "2":
            fn.run_test_cases(user_id)
        elif choice == "3":
            fn.display_records(fn.retrieve_tax_records(user_id))
        elif choice == "4":
            fn.display_records(fn.retrieve_tax_records())
        elif choice == "5":
            print("Logged out.")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 5.")


def main():

    print("=" * 50)
    print("   MALAYSIAN TAX INPUT PROGRAM (YA 2026)")
    print("=" * 50)
    while True:
        print("\n===== MAIN MENU =====")
        print("1. Register (new user)")
        print("2. Login (registered user)")
        print("3. Exit")
        choice = input("Select an option (1-3): ").strip()

        if choice == "1":
            register_menu()
        elif choice == "2":
            user_id = login_menu()
            if user_id is not None:
                user_menu(user_id)
        elif choice == "3":
            print("Thank you for using the program. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1, 2 or 3.")


if __name__ == "__main__":
    main()