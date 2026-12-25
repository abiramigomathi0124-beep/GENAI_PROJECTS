import requests
from bs4 import BeautifulSoup

URL = "https://www.bbc.com/news"

headers = {
    "User-Agent": "Mozilla/5.0"
}

try:
    # Fetch the webpage
    response = requests.get(URL, headers=headers, timeout=10)

    print("Status Code:", response.status_code)

    # Check the response
    if response.status_code == 200:

        soup = BeautifulSoup(response.text, "html.parser")

        # Find headline elements using the inspected CSS selector
        headlines = soup.select(
            "h2.IndexCardHeading-styles__CardHeadlineStyled-sc-c7d910a6-3"
        )

        # Store unique headlines
        unique_headlines = []

        for item in headlines:
            headline = item.get_text(strip=True)

            if headline and headline not in unique_headlines:
                unique_headlines.append(headline)

        # Print the top 5 headlines
        print("\nTop 5 BBC News Headlines:\n")

        for number, headline in enumerate(unique_headlines[:5], start=1):
            print(f"{number}. {headline}")

        if len(unique_headlines) == 0:
            print("No headlines found. The page may load content using JavaScript.")

    else:
        print("Failed to fetch the webpage.")

except requests.exceptions.RequestException as e:
    print("Error fetching the website:", e)