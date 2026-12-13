import csv
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

START_URL = "https://books.toscrape.com/"


def parse_page(html):
    soup = BeautifulSoup(html, "html.parser")
    books = []
    for card in soup.select("article.product_pod"):
        title = card.select_one("h3 a")["title"]
        price = card.select_one(".price_color").text.lstrip("£")
        books.append((title, float(price)))
    next_link = soup.select_one("li.next a")
    return books, next_link["href"] if next_link else None


def main():
    books = []
    url = START_URL
    while url:
        print("Читаю", url)
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        response.encoding = "utf-8"
        page_books, next_href = parse_page(response.text)
        books.extend(page_books)
        url = urljoin(url, next_href) if next_href else None
        time.sleep(0.5)

    with open("books.csv", "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(["название", "цена, £"])
        for title, price in books:
            writer.writerow([title, f"{price:.2f}".replace(".", ",")])

    print(f"Готово: {len(books)} книг сохранено в books.csv")


if __name__ == "__main__":
    main()
