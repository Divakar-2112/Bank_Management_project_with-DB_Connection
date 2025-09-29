import sqlite3
import datetime
import re

# ================= Database Setup =================
def init_db():
    conn = sqlite3.connect("bank.db")
    cur = conn.cursor()
    cur.execute(
        """CREATE TABLE IF NOT EXISTS users(
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            password TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            balance REAL DEFAULT 0
        )"""
    )
    cur.execute("""
         CREATE TABLE IF NOT EXISTS transactions (
             id INTEGER PRIMARY KEY AUTOINCREMENT,
             account_id INTEGER,
             description TEXT,
             timestamp TEXT
         )
     """)
    conn.commit()
    conn.close()

# ================= Bank Classes =================
class Bank:
    def __init__(self, user_id, name, password, email, balance=0):
        self.user_id = user_id
        self.name = name
        self.password = password
        self.email = email
        self.balance = balance

    def view_user(self):
        return f"Id:{self.user_id},Name:{self.name},Password:{self.password},Email:{self.email},Balance:{self.balance}"

    @staticmethod
    def account_create():
        conn = sqlite3.connect("bank.db")
        cur = conn.cursor()

        name = str(input("Enter a name: ")).upper()
        password = input("Enter a password: ")
        email = input("Enter an email: ").lower()

        valid_mail = r"^[a-zA-Z0-9]+@gmail\.com$"
        valid_pass = r"^[a-zA-Z0-9]{8,}$"

        if not re.match(valid_mail, email):
            print("⚠️ Invalid Email. Only Gmail accounts are allowed.")
        elif not re.match(valid_pass, password):
            print("⚠️ Password must be at least 8 chars, with upper, lower & digit.")
        else:
            try:
                cur.execute(
                    "INSERT INTO users (name,password,email,balance) VALUES (?,?,?,?)",
                    (name, password, email, 0),
                )
                conn.commit()
                print(f"✅ User {name} created successfully.")
            except sqlite3.IntegrityError:
                print("⚠️ Email already exists. Please try a different email.")
        conn.close()

class Account(Bank):

    # Internal method to add transaction to DB
    def _add_transaction(self, description):
        conn = sqlite3.connect("bank.db")
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO transactions (account_id, description, timestamp) VALUES (?,?,?)",
            (self.user_id, description, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()
        conn.close()

    # Update balance in DB
    def _update_balance(self):
        conn = sqlite3.connect("bank.db")
        cur = conn.cursor()
        cur.execute("UPDATE users SET balance=? WHERE user_id=?", (self.balance, self.user_id))
        conn.commit()
        conn.close()

    def check_balance(self):
        print(f"💰 Your Current Balance is: ₹{self.balance}")

    def deposit_amount(self, amount):
        if amount <= 0:
            print("❌ Amount must be positive")
            return
        self.balance += amount
        self._update_balance()
        self._add_transaction(f"Deposited ₹{amount} 💵")
        print(f"✅ ₹{amount} Deposited Successfully. 💵")

    def withdraw_amount(self, amount):
        if amount <= 0:
            print("❌ Amount must be positive.")
            return
        if self.balance >= amount:
            self.balance -= amount
            self._update_balance()
            self._add_transaction(f"Withdrawn ₹{amount} 💸")
            print(f"✅ ₹{amount} Withdrawn Successfully. 💸")
        else:
            print("⚠️ Insufficient balance.")

    def transfer_money(self, receiver_email, amount):
        if amount <= 0:
            print("❌ Amount must be positive.")
            return

        conn = sqlite3.connect("bank.db")
        cur = conn.cursor()
        cur.execute("SELECT user_id, name, balance FROM users WHERE email=?", (receiver_email,))
        rec = cur.fetchone()

        if not rec:
            print("⚠️ Receiver not found.")
            conn.close()
            return
        elif self.balance >= amount:
            rec_id, rec_name, rec_bal = rec
            self.balance -= amount
            new_rec_bal = rec_bal + amount

            # Update sender balance
            cur.execute("UPDATE users SET balance=? WHERE user_id=?", (self.balance, self.user_id))
            # Update receiver balance
            cur.execute("UPDATE users SET balance=? WHERE user_id=?", (new_rec_bal, rec_id))
            # Add transactions for both accounts
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cur.execute("INSERT INTO transactions (account_id, description, timestamp) VALUES (?,?,?)",
                        (self.user_id, f"Transferred ₹{amount} to {rec_name} 🔄", timestamp))
            cur.execute("INSERT INTO transactions (account_id, description, timestamp) VALUES (?,?,?)",
                        (rec_id, f"Received ₹{amount} from {self.name} 🔄", timestamp))
            conn.commit()
            conn.close()
            print(f"✅ ₹{amount} transferred successfully to {rec_name} 🔄.")
        else:
            print("⚠️ Insufficient balance for transfer.")
            conn.close()

    def transaction_amounts(self):
        conn = sqlite3.connect("bank.db")
        cur = conn.cursor()
        cur.execute("SELECT description, timestamp FROM transactions WHERE account_id=? ORDER BY id", (self.user_id,))
        rows = cur.fetchall()
        conn.close()
        if not rows:
            print("⚠️ No transactions yet.")
        else:
            print("📜 Transaction History:")
            for desc, ts in rows:
                print(f"- {ts} | {desc}")

# ================= Initialize DB =================
init_db()

# ================= Main Program =================
while True:
    try:
        choice = int(input(
            "\n================ 🏦 DCKAP Bank  =================\n\n"
            "1️⃣ Login\n2️⃣ Signup\n3️⃣ View Users\n4️⃣ Exit\n\nEnter your choice🚪: "
        ))
    except ValueError:
        print("⚠️ Invalid choice. Please enter a number.")
        continue

    if choice == 1:  # Login
        email = input("Enter your email: ")
        password = input("Enter your password: ")

        conn = sqlite3.connect("bank.db")
        cur = conn.cursor()
        cur.execute("SELECT user_id, name, password, email, balance FROM users WHERE email=? AND password=?", (email, password))
        row = cur.fetchone()
        conn.close()

        if row:
            log_in_user = Account(*row)
            print(f"✅ Welcome {log_in_user.name}, you have logged in successfully.")

            while True:
                try:
                    sub_choice = int(input(
                        "\n1️⃣ Check Balance\n2️⃣ Deposit\n3️⃣ Withdraw\n4️⃣ Transfer Money\n5️⃣ Transaction History\n6️⃣ Logout\n\nEnter your choice🚪: "
                    ))
                except ValueError:
                    print("⚠️ Invalid choice.")
                    continue

                if sub_choice == 1:
                    log_in_user.check_balance()
                elif sub_choice == 2:
                    try:
                        amt = float(input("Enter amount to deposit: "))
                        log_in_user.deposit_amount(amt)
                    except ValueError:
                        print("⚠️ Invalid amount.")
                elif sub_choice == 3:
                    try:
                        amt = float(input("Enter amount to withdraw: "))
                        log_in_user.withdraw_amount(amt)
                    except ValueError:
                        print("⚠️ Invalid amount.")
                elif sub_choice == 4:
                    rec_email = input("Enter receiver email: ")
                    if rec_email == log_in_user.email:
                        print("⚠️ You cannot transfer money to yourself.")
                        continue
                    try:
                        amt = float(input("Enter amount to transfer: "))
                        log_in_user.transfer_money(rec_email, amt)
                    except ValueError:
                        print("⚠️ Invalid amount.")
                elif sub_choice == 5:
                    log_in_user.transaction_amounts()
                elif sub_choice == 6:
                    print("⬅️ Logging out to main menu.")
                    break
                else:
                    print("⚠️ Invalid input. Please select correct option.")
        else:
            print("⚠️ Invalid email or password.")

    elif choice == 2:  # Signup
        Bank.account_create()

    elif choice == 3:  # View Users
        conn = sqlite3.connect("bank.db")
        cur = conn.cursor()
        cur.execute("SELECT user_id, name, password, email, balance FROM users")
        users = cur.fetchall()
        conn.close()
        print("Users Available:")
        for u in users:
            user = Bank(*u)
            print(user.view_user())

    elif choice == 4:
        print("🚪 Exiting DCKAP Bank. Goodbye!")
        break

    else:
        print("⚠️ Invalid input. Please select correct option.")
