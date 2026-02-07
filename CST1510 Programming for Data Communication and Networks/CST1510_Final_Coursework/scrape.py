import requests
from bs4 import BeautifulSoup


class CryptoScraper:
    def __init__(self):
        self._crypto_url = "https://crypto.com/price"
        self._gold_url = "https://crypto.com/price/golden-token"
        self._silver_url = "https://crypto.com/price/silver-token"
        self._crypto_list = []
        self._products_list = []

    def get_crypto_url(self):
        return self._crypto_url

    def get_gold_url(self):
        return self._gold_url

    def get_silver_url(self):
        return self._silver_url

    def get_crypto_info(self):
        return self._crypto_list

    def crypto_scrape(self):
        req = requests.get(self.get_crypto_url())
        soup = BeautifulSoup(req.content, "html.parser")

        names = soup.find_all('p', class_='chakra-text css-rkws3')

        prices = soup.find_all('p', class_='chakra-text css-13hqrwd')

        for name, price in zip(names, prices):
            name_text = name.get_text()
            price_text = price.get_text()
            price_text_without_extra_characters = price_text.replace("$", "").replace(",", "")
            self._crypto_list.append([f"{name_text} {price_text_without_extra_characters}"])

    def gold_scrape(self):
        req = requests.get(self.get_gold_url())
        soup = BeautifulSoup(req.content, "html.parser")

        names = soup.find('h1', class_='chakra-heading css-spkkpi')

        prices = soup.find('span', class_='chakra-text css-13hqrwd')

        for name, price in zip(names, prices):
            name_text = name.get_text()
            price_text = price.get_text()
            price_text_without_extra_characters = price_text.replace("$", "").replace(",", "").replace("USD", "")

            self._crypto_list.append([f"{name_text} {price_text_without_extra_characters}"])

    def silver_scrape(self):
        req = requests.get(self.get_silver_url())
        soup = BeautifulSoup(req.content, "html.parser")

        names = soup.find('h1', class_='chakra-heading css-spkkpi')

        prices = soup.find('span', class_='chakra-text css-13hqrwd')

        for name, price in zip(names, prices):
            name_text = name.get_text()
            price_text = price.get_text()
            price_text_without_extra_characters = price_text.replace("$", "").replace(",", "").replace("USD", "")

            self._crypto_list.append([f"{name_text} {price_text_without_extra_characters}"])

    def write_to_file(self, filename):
        with open(filename, 'w') as file:
            file.write("Crypto List:\n")
            for crypto in self._crypto_list:
                file.write(crypto[0] + "\n")

            file.write("\nProducts List:\n")
            for product in self._products_list:
                file.write(product + "\n")

# Create an instance of the CryptoScraper class
scraper = CryptoScraper()

# Scrape crypto data
scraper.crypto_scrape()
scraper.gold_scrape()
scraper.silver_scrape()

# Write the contents of the lists to a file
scraper.write_to_file("crypto_data.txt")
