import json
import os
from datetime import datetime

DATA_FILE = "expenses.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

def add_transaction(transactions):
    t_type = input("Type (income/expense): ").lower()
    if t_type not in ["income", "expense"]:
        print("Invalid type!")
        return
    amount = float(input("Amount: "))
    category = input("Category (food, transport, salary, etc): ")
    desc = input("Description: ")
    transactions.append({
        "type": t_type,
        "amount": amount,
        "category": category,
        "description": desc,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M")
    })
    print("✅ Transaction added!")

def list_transactions(transactions):
    if not transactions:
        print("No transactions yet.")
        return
    print("\n📋 Transactions:")
    print("-" * 60)
    for t in transactions:
        sign = "+" if t["type"] == "income" else "-"
        print(f"{t['date']} | {t['type'].upper():8} | ₹{t['amount']:>8} | {t['category']:10} | {t['description']}")
    print("-" * 60)

def show_balance(transactions):
    income = sum(t["amount"] for t in transactions if t["type"] == "income")
    expense = sum(t["amount"] for t in transactions if t["type"] == "expense")
    print(f"\n💰 Total Income: ₹{income}")
    print(f"💸 Total Expense: ₹{expense}")
    print(f"🏦 Current Balance: ₹{income - expense}")

def export_csv(transactions):
    if not transactions:
        print("No data to export.")
        return
    with open("expenses.csv", "w") as f:
        f.write("Date,Type,Amount,Category,Description\n")
        for t in transactions:
            f.write(f"{t['date']},{t['type']},{t['amount']},{t['category']},{t['description']}\n")
    print("✅ Exported to expenses.csv")

def main():
    transactions = load_data()
    print("🧾 Welcome to Expense Tracker!")
    
    while True:
        print("\nCommands: add, list, balance, export, quit")
        cmd = input("> ").lower()
        
        if cmd == "add":
            add_transaction(transactions)
            save_data(transactions)
        elif cmd == "list":
            list_transactions(transactions)
        elif cmd == "balance":
            show_balance(transactions)
        elif cmd == "export":
            export_csv(transactions)
        elif cmd == "quit":
            print("👋 Goodbye!")
            break
        else:
            print("Invalid command!")

if __name__ == "__main__":
    main()