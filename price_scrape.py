import requests
from bs4 import BeautifulSoup
import csv
import os
from datetime import datetime
import matplotlib.pyplot as plt
import pandas as pd

# --- CONFIG ---
PRODUCT_URL = "https://www.amazon.in/s?bbn=81107432031&rh=n%3A81107432031%2Cp_85%3A10440599031&_encoding=UTF8&content-id=amzn1.sym.58c90a12-100b-4a2f-8e15-7c06f1abe2be&pd_rd_r=1d1cb8c2-4ee6-4c61-8a48-1ed8b46b346c&pd_rd_w=Ltx9s&pd_rd_wg=zt522&pf_rd_p=58c90a12-100b-4a2f-8e15-7c06f1abe2be&pf_rd_r=VD4H2YKTDEFXB039YEZ4&ref=pd_hp_d_atf_unk"  # Replace with your product URL
CSV_FILENAME = "amazon_prices.csv"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:117.0) Gecko/20100101 Firefox/117.0",
    "Accept-Language": "en-US,en;q=0.9",
}

# --- FETCH PAGE ---
def fetch_page(url):
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f" Error fetching page: {e}")
        return None

# --- PARSE PRODUCT ---
def parse_product(html):
    if not html:
        return None, None

    soup = BeautifulSoup(html, "html.parser")

    # Product name
    name_tag = soup.select_one("#productTitle")
    product_name = name_tag.get_text(strip=True) if name_tag else "Unknown"

    # Price selectors (Amazon India)
    price_tag = soup.select_one("#priceblock_ourprice") \
        or soup.select_one("#priceblock_dealprice") \
        or soup.select_one("span.a-price span.a-offscreen")

    if not price_tag:
        print(" Could not find price on page.")
        return product_name, None

    price_text = price_tag.get_text(strip=True)
    try:
        price_clean = "".join(c for c in price_text if c.isdigit() or c == ".")
        product_price = float(price_clean)
    except ValueError:
        print(f" Failed to parse price: {price_text}")
        product_price = None

    return product_name, product_price

# --- SAVE TO CSV ---
def save_to_csv(product_name, price):
    file_exists = os.path.exists(CSV_FILENAME)
    with open(CSV_FILENAME, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["date", "product_name", "price"])
        today = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        writer.writerow([today, product_name, price])
        print(f" Saved: {today}, {product_name}, ₹{price}")

# --- SHOW TRENDS ---
def show_trends(product_name):
    prices = []
    try:
        with open(CSV_FILENAME, mode="r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row["product_name"] == product_name and row["price"]:
                    try:
                        prices.append(float(row["price"]))
                    except ValueError:
                        pass
    except FileNotFoundError:
        print(" No price history found yet.")
        return

    if prices:
        print("\n Price Trends:")
        print(f" Highest: ₹{max(prices)}")
        print(f" Lowest: ₹{min(prices)}")
        print(f" Average: ₹{sum(prices)/len(prices):.2f}")
    else:
        print(" No valid prices recorded yet.")

# --- PLOT TRENDS ---
def plot_price_trend():
    try:
        df = pd.read_csv(CSV_FILENAME)
        df["date"] = pd.to_datetime(df["date"])
        df = df.sort_values("date")

        plt.figure(figsize=(10, 5))
        plt.plot(df["date"], df["price"], marker='o', linestyle='-', color='teal')
        plt.title("Amazon Price Trend")
        plt.xlabel("Date")
        plt.ylabel("Price (INR)")
        plt.xticks(rotation=45)
        plt.grid(True)
        plt.tight_layout()
        plt.show()
    except Exception as e:
        print(f" Could not plot trend: {e}")

# --- MAIN ---
if __name__ == "__main__":
    print(" Tracking Amazon product price...")

    html = fetch_page(PRODUCT_URL)
    name, price = parse_product(html)

    if name and price is not None:
        save_to_csv(name, price)
        show_trends(name)
        plot_price_trend()
    else:
        print(" Failed to get product details or price.")

    print(" Done.")
