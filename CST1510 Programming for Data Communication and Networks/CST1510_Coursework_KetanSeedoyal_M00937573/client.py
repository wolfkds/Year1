import tkinter as tk
from tkinter import messagebox
from tkinter import simpledialog
import socket
import pickle
import hashlib
import mysql.connector


class InvestmentTradingPlatform:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Investment Trading Platform")
        self.root.geometry("600x400")
        self.root.configure(bg="black")
        self.db = None
        self.cursor = None

    def run(self):
        self.create_database_connection()
        self.create_gui()
        self.root.mainloop()
        self.close_database_connection()

    def create_database_connection(self):
        # Connect to the MySQL database
        self.db = mysql.connector.connect(
            host="localhost",
            user="root",
            password="MrWolf1415",
        )
        self.cursor = self.db.cursor()

        # Create the "Customer" database if it doesn't exist
        self.cursor.execute("CREATE DATABASE IF NOT EXISTS Customer")
        self.cursor.execute("USE Customer")

        # Create the "User" table if it doesn't exist
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS User (
                account_id VARCHAR(64) PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                password VARCHAR(100) NOT NULL,
                cash DECIMAL(10, 2)
            )
        """)
        self.db.commit()

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS Portfolio (
                transaction_id INT AUTO_INCREMENT PRIMARY KEY,
                account_id VARCHAR(64),
                transaction_type ENUM('Buy', 'Sell', 'In', 'Out'),
                amount DECIMAL(10, 2),
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (account_id) REFERENCES User(account_id)
            )
        """)
        self.db.commit()

    def close_database_connection(self):
        # Close the database connection
        if self.cursor:
            self.cursor.close()
        if self.db:
            self.db.close()

    def create_gui(self):
        welcome_label = tk.Label(self.root, text="Welcome to the Investment Trading Platform", fg="green",
                                 bg="black", font=("Impact", 16))
        welcome_label.pack(pady=40)

        login_message_label = tk.Label(self.root, text="Login to perform tradings", fg="white", bg="black",
                                       font=("Arial", 12))
        login_message_label.pack()

        frame = tk.Frame(self.root, bg="black")
        frame.pack(pady=30)

        create_account_button = tk.Button(self.root, text="Create Account", command=self.create_account,
                                          bg="green", fg="white")
        create_account_button.pack(padx=100)

        login_button = tk.Button(self.root, text="Login", command=self.login, bg="green", fg="white")
        login_button.pack()

    def create_account(self):
        def submit_account():
            name = name_entry.get()
            password = password_entry.get()

            # Check if the password already exists in the database
            query = "SELECT COUNT(*) FROM User WHERE password = %s"
            self.cursor.execute(query, (password,))
            result = self.cursor.fetchone()

            if result[0] == 0:
                cash = float(cash_entry.get())

                # Insert account details into the MySQL database
                account_id = hashlib.sha256((name + password).encode()).hexdigest()
                query = "INSERT INTO User (account_id, name, password, cash) VALUES (%s, %s, %s, %s)"
                values = (account_id, name, password, cash)
                self.cursor.execute(query, values)
                self.db.commit()

                messagebox.showinfo("Account Created",
                                    "Account created successfully!\nYour account ID is: " + account_id)
                create_account_window.destroy()
            else:
                messagebox.showerror("Invalid Password",
                                     "Password already exists. Please choose a different password.")

        create_account_window = tk.Toplevel()
        create_account_window.title("Create Account")
        create_account_window.geometry("600x400")
        create_account_window.configure(bg="black")

        name_label = tk.Label(create_account_window, text="Name:", bg="green", fg="white")
        name_label.place(relx=0.5, rely=0.3, anchor="center")
        name_entry = tk.Entry(create_account_window, bg="green", fg="white")
        name_entry.place(relx=0.5, rely=0.4, anchor="center")

        password_label = tk.Label(create_account_window, text="Password:", bg="green", fg="white")
        password_label.place(relx=0.5, rely=0.5, anchor="center")
        password_entry = tk.Entry(create_account_window, show="*", bg="green", fg="white")
        password_entry.place(relx=0.5, rely=0.6, anchor="center")

        cash_label = tk.Label(create_account_window, text="Cash:", bg="green", fg="white")
        cash_label.place(relx=0.5, rely=0.7, anchor="center")
        cash_entry = tk.Entry(create_account_window, bg="green", fg="white")
        cash_entry.place(relx=0.5, rely=0.8, anchor="center")

        submit_button = tk.Button(create_account_window, text="Submit", command=submit_account, bg="green", fg="white")
        submit_button.place(relx=0.5, rely=0.9, anchor="center")

    def login(self):
        def submit_login():
            name = name_entry.get()
            password = password_entry.get()
            account_id = hashlib.sha256((name + password).encode()).hexdigest()

            # Retrieve account details from the MySQL database
            query = "SELECT name, password FROM User WHERE account_id = %s"
            self.cursor.execute(query, (account_id,))
            result = self.cursor.fetchone()

            if result and result[1] == password:
                messagebox.showinfo("Login Successful", "Login successful!\nWelcome, " + result[0])
                login_window.destroy()
                self.show_menu(account_id)
            else:
                messagebox.showerror("Invalid Credentials", "Invalid name or password. Please try again.")

        login_window = tk.Toplevel()
        login_window.title("Login")
        login_window.geometry("600x400")
        login_window.configure(bg="black")

        name_label = tk.Label(login_window, text="Name:", bg="green", fg="white")
        name_label.place(relx=0.5, rely=0.4, anchor="center")
        name_entry = tk.Entry(login_window, bg="green", fg="white")
        name_entry.place(relx=0.5, rely=0.5, anchor="center")

        password_label = tk.Label(login_window, text="Password:", bg="green", fg="white")
        password_label.place(relx=0.5, rely=0.6, anchor="center")
        password_entry = tk.Entry(login_window, show="*", bg="green", fg="white")
        password_entry.place(relx=0.5, rely=0.7, anchor="center")

        submit_button = tk.Button(login_window, text="Submit", command=submit_login, bg="green", fg="white")
        submit_button.place(relx=0.5, rely=0.8, anchor="center")

    def show_menu(self, account_id):
        menu_window = tk.Toplevel()
        menu_window.title("Menu")
        menu_window.geometry("600x400")
        menu_window.configure(bg="black")

        def invest_now():
            crypto_data = self.load_crypto_data()
            self.display_crypto_data(crypto_data)

            selected_crypto = self.choose_crypto(crypto_data)
            if selected_crypto:
                invest_window = tk.Toplevel()
                invest_window.title("Invest Now")
                invest_window.geometry("300x200")
                invest_window.configure(bg="black")

                buy_sell_var = tk.StringVar()
                buy_sell_var.set("Buy")

                buy_radio_button = tk.Radiobutton(invest_window, text="Buy", variable=buy_sell_var, value="Buy",
                                                  bg="green", fg="white")
                buy_radio_button.pack(anchor="center")

                sell_radio_button = tk.Radiobutton(invest_window, text="Sell", variable=buy_sell_var, value="Sell",
                                                   bg="green", fg="white")
                sell_radio_button.pack(anchor="center")

                submit_button = tk.Button(invest_window, text="Submit",
                                          command=lambda: self.handle_investment(selected_crypto, buy_sell_var.get(),
                                                                                account_id), bg="green", fg="white")
                submit_button.pack(anchor="center")
            else:
                messagebox.showerror("Invalid Choice", "Invalid choice. Please try again.")

        def view_portfolio():
            query = """
                SELECT p.transaction_id, p.transaction_type, p.amount, p.timestamp 
                FROM Portfolio p
                JOIN User u ON u.account_id = p.account_id
                WHERE u.account_id = %s
            """
            self.cursor.execute(query, (account_id,))
            portfolio = self.cursor.fetchall()

            if portfolio:
                messagebox.showinfo("Portfolio",
                                    "Portfolio Transactions:\n" + "\n".join([f"Transaction ID: {t[0]}\nTransaction Type: "
                                                                             f"{t[1]}\nAmount: {t[2]}\nTimestamp: "
                                                                             f"{t[3]}\n" for t in portfolio]))
            else:
                messagebox.showinfo("Portfolio", "Portfolio is empty.")

        def money_in_out():
            money_in_or_out = money_in_out_var.get()
            if money_in_or_out == "In":
                amount = float(amount_entry.get())
                update_query = "UPDATE User SET cash = cash + %s WHERE account_id = %s"
                self.cursor.execute(update_query, (amount, account_id))
                self.db.commit()
                messagebox.showinfo("Money In", "Money deposited successfully!")
            elif money_in_or_out == "Out":
                amount = float(amount_entry.get())
                update_query = "UPDATE User SET cash = cash - %s WHERE account_id = %s"
                self.cursor.execute(update_query, (amount, account_id))
                self.db.commit()
                messagebox.showinfo("Money Out", "Money withdrawn successfully!")
            else:
                messagebox.showerror("Invalid Option", "Invalid option. Please try again.")

        invest_button = tk.Button(menu_window, text="Invest Now", command=invest_now, bg="green", fg="white")
        invest_button.pack(pady=10)

        view_portfolio_button = tk.Button(menu_window, text="View Portfolio",
                                          command=view_portfolio, bg="green", fg="white")
        view_portfolio_button.pack(pady=5)

        money_in_out_frame = tk.Frame(menu_window, bg="black")
        money_in_out_frame.pack()

        money_in_out_label = tk.Label(money_in_out_frame, text="Money In/Out:", bg="green", fg="white")
        money_in_out_label.grid(row=0, column=0)

        money_in_out_var = tk.StringVar(money_in_out_frame)
        money_in_out_var.set("In")
        money_in_out_option_menu = tk.OptionMenu(money_in_out_frame, money_in_out_var, "In", "Out")
        money_in_out_option_menu.config(bg="green", fg="white")
        money_in_out_option_menu.grid(row=0, column=1)

        amount_label = tk.Label(money_in_out_frame, text="Amount:", bg="green", fg="white")
        amount_label.grid(row=1, column=0)

        amount_entry = tk.Entry(money_in_out_frame, bg="green", fg="white")
        amount_entry.grid(row=1, column=1)

        money_in_out_button = tk.Button(money_in_out_frame, text="Submit", command=money_in_out, bg="green", fg="white")
        money_in_out_button.grid(row=2, columnspan=2)

        # Center the content in the menu_window
        menu_window.update_idletasks()
        width = menu_window.winfo_width()
        height = menu_window.winfo_height()
        x = (menu_window.winfo_screenwidth() // 2) - (width // 2)
        y = (menu_window.winfo_screenheight() // 2) - (height // 2)
        menu_window.geometry(f"{width}x{height}+{x}+{y}")

        self.root.withdraw()  # Hide the main window

    def load_crypto_data(self):
        # Send request to the server to retrieve crypto data
        request = {'command': 'load_crypto_data', 'args': None}
        response = self.send_request(request)
        return response

    def display_crypto_data(self, crypto_data):
        crypto_text = "\n".join([f"{crypto}: ${price}" for crypto, price in crypto_data.items()])
        messagebox.showinfo("Crypto Data", "Crypto Data:\n" + crypto_text)

    def choose_crypto(self, crypto_data):
        selected_crypto = simpledialog.askstring("Choose Crypto",
                                                 "Enter the name of the crypto you want to invest in:")
        if selected_crypto in crypto_data:
            return selected_crypto
        else:
            return None

    def handle_investment(self, selected_crypto, action, account_id):
        if action == "Buy":
            self.buy_crypto(selected_crypto, account_id)
        elif action == "Sell":
            self.sell_crypto(selected_crypto, account_id)
        else:
            messagebox.showerror("Invalid Action", "Invalid action. Please try again.")

    def buy_crypto(self, selected_crypto, account_id):
        amount = simpledialog.askfloat("Buy Crypto", "Enter the amount of cash you would like to invest:")
        crypto_price = self.get_crypto_price(selected_crypto)
        if crypto_price is not None:
            quantity = amount / crypto_price
            if account_id is not None:
                update_query = "UPDATE User SET cash = cash - %s WHERE account_id = %s"
                self.cursor.execute(update_query, (amount, account_id))
                self.db.commit()

                insert_query = "INSERT INTO Portfolio (account_id, transaction_type, amount) VALUES (%s, 'Buy', %s)"
                self.cursor.execute(insert_query, (account_id, quantity))
                self.db.commit()

                messagebox.showinfo("Transaction Completed",
                                    f"Transaction completed. You have successfully bought {quantity} of {selected_crypto}")
            else:
                messagebox.showerror("Error", "Error: Unable to retrieve account ID.")
        else:
            messagebox.showerror("Error", f"Error: Unable to get the price of {selected_crypto}")

    def sell_crypto(self, selected_crypto, account_id):
        amount = simpledialog.askfloat("Sell Crypto", "Enter the amount of cash you would like to sell:")
        crypto_price = self.get_crypto_price(selected_crypto)
        if crypto_price is not None:
            quantity = amount / crypto_price
            if account_id is not None:
                update_query = "UPDATE User SET cash = cash + %s WHERE account_id = %s"
                self.cursor.execute(update_query, (amount, account_id))
                self.db.commit()

                insert_query = "INSERT INTO Portfolio (account_id, transaction_type, amount) VALUES (%s, 'Sell', %s)"
                self.cursor.execute(insert_query, (account_id, quantity))
                self.db.commit()

                messagebox.showinfo("Transaction Completed", f"Transaction completed. You have successfully sold "
                                                             f"{quantity} of {selected_crypto}")

            else:
                messagebox.showerror("Error", "Error: Unable to retrieve account ID.")
        else:
            messagebox.showerror("Error", f"Error: Unable to get the price of {selected_crypto}")

    def get_crypto_price(self, crypto):
        # Send request to the server to retrieve crypto price
        request = {'command': 'get_crypto_price', 'args': crypto}
        response = self.send_request(request)
        return response

    @staticmethod
    def send_request(request):
        HOST = 'localhost'
        PORT = 5000

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
            client_socket.connect((HOST, PORT))
            request_data = pickle.dumps(request)

            # Send the length of the request data
            client_socket.sendall(len(request_data).to_bytes(4, 'big'))

            # Send the request data
            client_socket.sendall(request_data)

            # Receive the length of the response data
            response_length = int.from_bytes(client_socket.recv(4), 'big')

            # Receive the response data
            response_data = b''
            while len(response_data) < response_length:
                data = client_socket.recv(4096)
                if not data:
                    break
                response_data += data

            response = pickle.loads(response_data)
            return response


if __name__ == "__main__":
    platform = InvestmentTradingPlatform()
    platform.run()
