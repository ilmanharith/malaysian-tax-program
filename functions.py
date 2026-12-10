import os
import pandas as pd

USERS_FILE = "users.csv"
TAX_RECORDS_FILE = "tax_records.csv"
YEAR_OF_ASSESSMENT = 2026
REBATE_AMOUNT = 400.00
REBATE_INCOME_LIMIT = 35000.00

TAX_BANDS = [
    (5000, 0.00),
    (20000, 0.01),
    (35000, 0.03),
    (50000, 0.06),
    (70000, 0.11),
    (100000, 0.19),
    (400000, 0.25),
    (600000, 0.26),
    (2000000, 0.28),
    (float("inf"), 0.30),
]

USER_COLUMNS = ["User ID", "IC Number"]
TAX_COLUMNS = [
    "User ID",
    "Test Case ID",
    "Year of Assessment",
    "Annual Income",
    "Total Tax Relief",
    "Chargeable Income",
    "Tax Before Rebate",
    "Tax Rebate",
    "Final Tax Payable",
]

# The five official test cases: (Test Case ID, Annual Income, Total Tax Relief)
TEST_CASES = [
    ("T01", 9000, 9000),
    ("T02", 40000, 9000),
    ("T03", 65000, 14000),
    ("T04", 120000, 18000),
    ("T05", 83000, 12000),
]

def format_rm(amount):
    """Return a monetary value as a string in RM with two decimal places."""
    return f"RM{amount:,.2f}"


# ----------------------------------------------------------------------
# Validation functions
# ----------------------------------------------------------------------
def validate_user_id(user_id):

    return (
        isinstance(user_id, str)
        and 3 <= len(user_id) <= 20
        and user_id.replace("_", "").isalnum()
    )


def validate_ic(ic_number):

    return isinstance(ic_number, str) and len(ic_number) == 12 and ic_number.isdigit()


def get_amount_input(prompt):

    while True:
        raw = input(prompt).strip().replace(",", "")
        try:
            value = float(raw)
        except ValueError:
            print("Invalid input. Please enter a numeric value (e.g. 45000).")
            continue
        if value != value or value in (float("inf"), float("-inf")):
            print("Invalid input. Please enter a finite number.")
            continue
        if value < 0:
            print("Invalid input. The amount cannot be negative.")
            continue
        return value


# ----------------------------------------------------------------------
# CSV helpers (handle missing / empty / corrupted files)
# ----------------------------------------------------------------------
def load_csv(file_name, columns):
    if not os.path.exists(file_name):
        return pd.DataFrame(columns=columns)
    try:
        df = pd.read_csv(file_name, dtype=str, keep_default_na=False)
    except (pd.errors.EmptyDataError, pd.errors.ParserError, OSError) as error:
        print(f"Warning: could not read {file_name} ({error}). Starting with empty data.")
        return pd.DataFrame(columns=columns)
    for column in columns:
        if column not in df.columns:
            df[column] = ""
    return df[columns]


def save_csv(df, file_name):

    try:
        df.to_csv(file_name, index=False)
        return True
    except (PermissionError, OSError) as error:
        print(f"Error: could not write to {file_name} ({error}).")
        return False


# ----------------------------------------------------------------------
# User registration and authentication
# ----------------------------------------------------------------------
def user_exists(user_id):

    users_df = load_csv(USERS_FILE, USER_COLUMNS)
    return user_id in users_df["User ID"].values


def register_user(user_id, ic_number):
    if not validate_user_id(user_id):
        return False, "Invalid User ID. Use 3-20 letters, digits or underscores."
    if not validate_ic(ic_number):
        return False, "Invalid IC number. It must contain exactly 12 digits."
    if user_exists(user_id):
        return False, "User ID already exists. Please choose another User ID."

    user_list = [user_id, ic_number]                    # list
    user_dict = dict(zip(USER_COLUMNS, user_list))      # list -> dictionary
    users_df = load_csv(USERS_FILE, USER_COLUMNS)
    new_df = pd.DataFrame([user_dict])                  # dictionary -> DataFrame
    users_df = pd.concat([users_df, new_df], ignore_index=True)
    if save_csv(users_df, USERS_FILE):
        return True, "Registration successful."
    return False, "Registration failed because the file could not be saved."


def authenticate_user(user_id, password):
    users_df = load_csv(USERS_FILE, USER_COLUMNS)
    match = users_df[users_df["User ID"] == user_id]
    if match.empty:
        return False
    registered_ic = str(match.iloc[0]["IC Number"])
    return len(password) == 4 and password == registered_ic[-4:]


# ----------------------------------------------------------------------
# Tax calculation
# ----------------------------------------------------------------------
def calculate_chargeable_income(annual_income, total_relief):

    return max(annual_income - total_relief, 0.0)


def calculate_tax_before_rebate(chargeable_income):
    tax = 0.0
    lower_limit = 0.0
    for upper_limit, rate in TAX_BANDS:
        if chargeable_income > lower_limit:
            taxable_in_band = min(chargeable_income, upper_limit) - lower_limit
            tax += taxable_in_band * rate
            lower_limit = upper_limit
        else:
            break
    return round(tax, 2)


def calculate_rebate(chargeable_income):

    if chargeable_income <= REBATE_INCOME_LIMIT:
        return REBATE_AMOUNT
    return 0.0


def calculate_tax(annual_income, total_relief):
    chargeable_income = calculate_chargeable_income(annual_income, total_relief)
    tax_before_rebate = calculate_tax_before_rebate(chargeable_income)
    rebate = calculate_rebate(chargeable_income)
    final_tax = max(tax_before_rebate - rebate, 0.0)
    return [
        round(chargeable_income, 2),
        round(tax_before_rebate, 2),
        round(rebate, 2),
        round(final_tax, 2),
    ]


# ----------------------------------------------------------------------
# Data organisation (list -> dictionary -> DataFrame)
# ----------------------------------------------------------------------
def build_record_list(user_id, test_case_id, annual_income, total_relief, results):

    chargeable_income, tax_before_rebate, rebate, final_tax = results
    return [
        user_id,
        test_case_id,
        YEAR_OF_ASSESSMENT,
        round(annual_income, 2),
        round(total_relief, 2),
        chargeable_income,
        tax_before_rebate,
        rebate,
        final_tax,
    ]


def record_list_to_dict(record_list):

    return dict(zip(TAX_COLUMNS, record_list))


def records_to_dataframe(list_of_dicts):
    """Convert a list of dictionaries into a pandas DataFrame."""
    return pd.DataFrame(list_of_dicts, columns=TAX_COLUMNS)


def display_result(record_dict):

    print("\n" + "=" * 50)
    print("        TAX CALCULATION RESULT (YA 2026)")
    print("=" * 50)
    print(f"User ID             : {record_dict['User ID']}")
    print(f"Test Case ID        : {record_dict['Test Case ID']}")
    print(f"Annual Income       : {format_rm(record_dict['Annual Income'])}")
    print(f"Total Tax Relief    : {format_rm(record_dict['Total Tax Relief'])}")
    print(f"Chargeable Income   : {format_rm(record_dict['Chargeable Income'])}")
    print(f"Tax Before Rebate   : {format_rm(record_dict['Tax Before Rebate'])}")
    print(f"Tax Rebate          : {format_rm(record_dict['Tax Rebate'])}")
    print(f"Final Tax Payable   : {format_rm(record_dict['Final Tax Payable'])}")
    print("=" * 50)


# ----------------------------------------------------------------------
# Saving and retrieving tax records
# ----------------------------------------------------------------------
def save_tax_records(list_of_dicts):
    new_df = records_to_dataframe(list_of_dicts)
    existing_df = load_csv(TAX_RECORDS_FILE, TAX_COLUMNS)

    # Remove older copies of the same test case for the same user
    for record in list_of_dicts:
        if record["Test Case ID"] != "N/A":
            keep_rows = (existing_df["User ID"] != record["User ID"]) | (
                    existing_df["Test Case ID"] != record["Test Case ID"]
            )
            existing_df = existing_df.loc[keep_rows]

    combined_df = pd.concat([existing_df, new_df], ignore_index=True)
    return save_csv(combined_df, TAX_RECORDS_FILE)


def retrieve_tax_records(user_id=None):
    df = load_csv(TAX_RECORDS_FILE, TAX_COLUMNS)
    if user_id is not None:
        df = df[df["User ID"] == user_id]
    numeric_columns = TAX_COLUMNS[3:]
    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    return df.reset_index(drop=True)


def display_records(df):

    if df.empty:
        print("\nNo tax records found.")
        return
    show_df = df.copy()
    money_columns = TAX_COLUMNS[3:]
    for column in money_columns:
        show_df[column] = show_df[column].map(lambda value: f"{value:,.2f}")
    print("\nSaved Tax Records (all amounts in RM):")
    print(show_df.to_string(index=False))


def run_test_cases(user_id):
    list_of_lists = []
    for test_id, income, relief in TEST_CASES:
        results = calculate_tax(income, relief)
        list_of_lists.append(build_record_list(user_id, test_id, income, relief, results))

    list_of_dicts = [record_list_to_dict(record) for record in list_of_lists]
    df = records_to_dataframe(list_of_dicts)

    print("\nStep 1 - List of lists:")
    for record in list_of_lists:
        print(record)
    print("\nStep 2 - List of dictionaries:")
    for record in list_of_dicts:
        print(record)
    print("\nStep 3 - pandas DataFrame:")
    print(df.to_string(index=False))

    saved = save_tax_records(list_of_dicts)
    if saved:
        print(f"\nStep 4 - All five test cases saved to {TAX_RECORDS_FILE}.")
    return saved