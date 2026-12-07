
"""
ISM2411 Capstone - Accounting Analysis
Accounts Payable Ledger

Author: Alexa Grant
Date: December 6, 2026

Business Questions:
1. Which types of expenses does the company spend the most money on?
2. Are there certain departments that tend to have higher invoice amounts than others?
3. Do invoices with different payment terms take different amounts of time to get paid?

AI Disclosure: ChatGPT was used for help with with Python syntax and debugging
"""

# M13- Dataset chosen & inspected

# Issues:
# "Amount" is stored as str
# - 29 missing invoice dates
# - 103 missing department values
# - 96 values missing for "Days to pay"
# - Unusully large maximum "Days to pay" value of 9999
# - 40 duplicate rows
# - 134 negative amounts
# - misspelled expense categories - "office suplies", "Sofware"
# - Capitalization errors in Expense categories
# - Extra spaces in Expense categories
# -"pending" invoice date


import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# --- 1. LOAD ---

# Load the accounting dataset
DATA_FILE = "Data/capstone_accounting.csv"
df = pd.read_csv(DATA_FILE)

print("Raw dataset shape:")
print(df.shape)

print("\nFirst five rows:")
print(df.head())

print("\nColumn information:")
df.info()

print("\nMissing values:")
print(df.isnull().sum())

print("\nDescriptive statistics:")
print(df.describe())

# --- 2. CLEAN ---

# Standardize column names by making them lowercase and replacing spaces with underscores 
df.columns = df.columns.str.lower().str.replace(" ", "_")

print("\nCleaned column names:")
print(df.columns.tolist())

print(df.columns.tolist())

# Remove exact duplicate rows
df = df.drop_duplicates()

# Convert invoice dates into datetime format 
# Invalid dates, including "pending", become missing values.
df["invoice_date"] = pd.to_datetime(
    df["invoice_date"],
    format="mixed",
    errors="coerce"
)

# Convert Amount from text into numeric values.
# Remove dollar signs and commas first.
df["amount"] = df["amount"].str.replace("$", "", regex=False)
df["amount"] = df["amount"].str.replace(",", "", regex=False)
df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

print("\nCleaned dataset shape:")
print(df.shape)

print("\nUpdated data types:")
print(df.dtypes)

print("\nMissing values after initial cleaning:")
print(df.isnull().sum())

print("\nAmount column preview:")
print(df["amount"].head())

# Remove extra spaces and standardize capitalization
df["expense_category"] = df["expense_category"].str.strip().str.title()

# Correct misspelled expense categories
df["expense_category"] = df["expense_category"].replace({
    "Office Suplies": "Office Supplies",
    "Sofware": "Software"
})

print("\nExpense categories after cleaning:")
print(df["expense_category"].value_counts())

# Replace missing department values with "Unknown"
df["department"] = df["department"].fillna("Unknown")

# Replace impossible payment-time values with missing values
df.loc[df["days_to_pay"] == 9999, "days_to_pay"] = pd.NA

# Fill missing payment times with the median
median_days = df["days_to_pay"].median()
df["days_to_pay"] = df["days_to_pay"].fillna(median_days)

print("\nMissing values after cleaning:")
print(df.isnull().sum())

print("\nPayment days after cleaning:")
print(df["days_to_pay"].describe())

# Check how many invoice dates are missing
print("\nMissing invoice dates:")
print(df["invoice_date"].isnull().sum())

# Display invoices with missing dates
print(df[df["invoice_date"].isnull()].head())

# Keep invoices with missing dates because their other
# accounting information is still useful.

print("\nFinal cleaned dataset shape:")
print(df.shape)

print("\nFinal missing values:")
print(df.isnull().sum())

print("\nFinal data types:")
print(df.dtypes)

# --- 3. DERIVED COLUMNS ---

# Extract the invoice month and quarter from the invoice date.
df["invoice_month"] = df["invoice_date"].dt.month
df["invoice_quarter"] = df["invoice_date"].dt.quarter

print("\nDerived columns:")
print(df[["invoice_date", "invoice_month", "invoice_quarter"]].head())

# --- 4. DESCRIPTIVE SUMMARY ---

print("\nDescriptive statistics (clean):")
print(df.describe())

print("\nTotal amount by expense category:")
print(
    df.groupby("expense_category")["amount"]
    .sum()
    .sort_values(ascending=False)
)

print("\nAverage payment days by department:")
print(
    df.groupby("department")["days_to_pay"]
    .mean()
    .sort_values(ascending=False)
)

# --- 5. BUSINESS QUESTION 1 ---

# Which types of expenses does the company spend the most money on?

category_spending = df.groupby("expense_category")["amount"].sum().sort_values(ascending=False)

plt.figure(figsize=(10, 5))
category_spending.plot(kind="bar")

plt.title("Total Spending by Expense Category")
plt.xlabel("Expense Category")
plt.ylabel("Total Spending ($)")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig("Charts/question1_category_spending.png")
plt.show()
plt.close()

# --- 6. BUSINESS QUESTION 2 ---

# Are there certain departments that tend to have higher invoice amounts than others?

department_amounts = df.groupby("department")["amount"].mean().sort_values(ascending=False)

print("\nAverage Invoice Amount by Department:")
print(department_amounts)

plt.figure(figsize=(10, 5))
department_amounts.plot(kind="bar")

plt.title("Average Invoice Amount by Department")
plt.xlabel("Department")
plt.ylabel("Average Invoice Amount ($)")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig("Charts/question2_department_amounts.png")
plt.show()
plt.close()

# --- 7. BUSINESS QUESTION 3 ---

# Do invoices with different payment terms take different amounts of time to get paid?

payment_days = df.groupby("payment_terms")["days_to_pay"].mean().sort_values(ascending=False)

print("\nAverage Payment Days by Payment Terms:")
print(payment_days)

plt.figure(figsize=(10, 5))
payment_days.plot(kind="bar")

plt.title("Average Payment Days by Payment Terms")
plt.xlabel("Payment Terms")
plt.ylabel("Average Days to Pay")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig("Charts/question3_payment_terms.png")
plt.show()
plt.close()

# --- 8. SAVE CLEAN DATA ---

# Save the cleaned accounting dataset
df.to_csv("Data/clean_accounting.csv", index=False)

print("\nCleaned accounting dataset saved successfully.")