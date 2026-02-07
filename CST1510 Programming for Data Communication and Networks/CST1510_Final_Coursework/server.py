import hashlib
import mysql.connector
import socket
import pickle


class CryptoInvestmentSystem:
    def __init__(self):
        self.db = mysql.connector.connect(
            host="localhost",
            user="root",
            password="MrWolf1415",
        )
        self.cursor = self.db.cursor()
        self.crypto_data = {}

    def setup_database(self):
        # Create and set up the database and tables for the system
        self.cursor.execute("CREATE DATABASE IF NOT EXISTS Customer")
        self.cursor.execute("USE Customer")

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS User (
                account_id VARCHAR(64) PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                password VARCHAR(100) NOT NULL,
                cash DECIMAL(10, 2)
            )
        """)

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

    def load_crypto_data(self):
        # Load the crypto data from a file into memory
        self.crypto_data = {}
        with open("crypto_data.txt", "r") as file:
            lines = file.readlines()
            for line in lines:
                line = line.strip()
                if line and "Crypto List:" not in line and "Products List:" not in line:
                    parts = line.split()
                    if len(parts) >= 2:
                        crypto_name = " ".join(parts[:-1])
                        crypto_price = float(parts[-1])
                        self.crypto_data[crypto_name] = crypto_price

    def display_crypto_data(self):
        # Display the current crypto data
        crypto_text = "\n".join([f"{crypto}: ${price}" for crypto, price in self.crypto_data.items()])
        print("Crypto Data:\n" + crypto_text)

    def choose_crypto(self):
        # Prompt the user to choose a crypto to invest in
        selected_crypto = input("Enter the name of the crypto you want to invest in: ")
        if selected_crypto in self.crypto_data:
            return selected_crypto
        else:
            return None

    def buy_crypto(self, selected_crypto, account_id):
        # Buy the selected crypto with the specified amount of cash
        amount = float(input("Enter the amount of cash you would like to invest: "))
        crypto_price = self.get_crypto_price(selected_crypto)
        if crypto_price is not None:
            quantity = amount / crypto_price
            if account_id is not None:
                # Update user's cash balance
                update_query = "UPDATE User SET cash = cash - %s WHERE account_id = %s"
                self.cursor.execute(update_query, (amount, account_id))
                self.db.commit()

                # Insert transaction into portfolio
                insert_query = "INSERT INTO Portfolio (account_id, transaction_type, amount) VALUES (%s, 'Buy', %s)"
                self.cursor.execute(insert_query, (account_id, quantity))
                self.db.commit()

                print(f"Transaction completed. You have successfully bought {quantity} of {selected_crypto}")
            else:
                print("Error: Unable to retrieve account ID.")
        else:
            print(f"Error: Unable to get the price of {selected_crypto}")

    def sell_crypto(self, selected_crypto, account_id):
        # Sell the selected crypto and receive the specified amount of cash
        amount = float(input("Enter the amount of cash you would like to sell: "))
        crypto_price = self.get_crypto_price(selected_crypto)
        if crypto_price is not None:
            quantity = amount / crypto_price
            if account_id is not None:
                # Update user's cash balance
                update_query = "UPDATE User SET cash = cash + %s WHERE account_id = %s"
                self.cursor.execute(update_query, (amount, account_id))
                self.db.commit()

                # Insert transaction into portfolio
                insert_query = "INSERT INTO Portfolio (account_id, transaction_type, amount) VALUES (%s, 'Sell', %s)"
                self.cursor.execute(insert_query, (account_id, quantity))
                self.db.commit()

                print(f"Transaction completed. You have successfully sold {quantity} of {selected_crypto}")
            else:
                print("Error: Unable to retrieve account ID.")
        else:
            print(f"Error: Unable to get the price of {selected_crypto}")

    def get_crypto_price(self, crypto):
        # Get the price of the specified crypto
        if crypto in self.crypto_data:
            return self.crypto_data[crypto]
        else:
            return None

    def get_account_id(self, name, password):
        # Get the account ID for the specified user
        account_id = hashlib.sha256((name + password).encode()).hexdigest()

        query = "SELECT account_id FROM User WHERE account_id = %s"
        self.cursor.execute(query, (account_id,))
        result = self.cursor.fetchone()

        if result:
            return account_id
        else:
            return None

    def start_server(self):
        # Start the server to handle client requests
        HOST = 'localhost'
        PORT = 5000

        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.bind((HOST, PORT))
        server_socket.listen()

        while True:
            print("Server is listening for connections...")
            client_socket, address = server_socket.accept()
            print(f"Connection established with {address}")

            request_length = int.from_bytes(client_socket.recv(4), 'big')
            request_data = b''
            while len(request_data) < request_length:
                data = client_socket.recv(4096)
                request_data += data

            request = pickle.loads(request_data)
            print("Received request:", request)

            command = request['command']
            args = request['args']
            response = None

            if command == 'get_account_id':
                name, password = args
                response = self.get_account_id(name, password)
            elif command == 'load_crypto_data':
                self.load_crypto_data()
                response = self.crypto_data
            elif command == 'get_crypto_price':
                crypto = args
                response = self.get_crypto_price(crypto)

            response_data = pickle.dumps(response)
            response_length = len(response_data).to_bytes(4, 'big')
            client_socket.sendall(response_length + response_data)

            client_socket.close()
            print("Connection closed")


if __name__ == "__main__":
    # Create an instance of CryptoInvestmentSystem
    crypto_investment_system = CryptoInvestmentSystem()
    # Set up the database
    crypto_investment_system.setup_database()
    # Start the server
    crypto_investment_system.start_server()
