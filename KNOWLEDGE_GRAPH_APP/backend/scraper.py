
import requests
from bs4 import BeautifulSoup
from pathlib import Path
from urllib.parse import urljoin
import json


# ==========================================
# CONFIGURATION
# ==========================================

BASE_URL = "https://www.tn.gov.in/"
LIST_URL = "https://www.tn.gov.in/scheme_list.php?dep_id=Mg=="

SCHEME_NAME = "Training to Farmers"

DATA_FOLDER = Path(__file__).resolve().parent.parent / "data"
DATA_FOLDER.mkdir(parents=True, exist_ok=True)


# ==========================================
# CREATE SESSION
# ==========================================

def create_session():

    session = requests.Session()

    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9"
    })

    return session


# ==========================================
# FETCH SCHEME LIST AND FIND DETAIL LINK
# ==========================================

def find_scheme_link(session):

    print("Opening department scheme list...")

    response = session.get(LIST_URL, timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "lxml")

    for link in soup.find_all("a", href=True):

        link_text = link.get_text(" ", strip=True)

        if link_text.casefold() == SCHEME_NAME.casefold():

            detail_url = urljoin(response.url, link["href"])

            print("\nScheme found:", link_text)
            print("Detail URL:", detail_url)

            return detail_url

    print("\nScheme link not found.")
    return None


# ==========================================
# FETCH SCHEME DETAILS
# ==========================================

def fetch_scheme_details(session, detail_url):

    print("\nOpening individual scheme page...")

    try:

        response = session.get(
            detail_url,
            headers={"Referer": LIST_URL},
            timeout=30,
            allow_redirects=True
        )

        print("\nStatus code:", response.status_code)
        print("Final URL:", response.url)

        response.raise_for_status()

        # Save the raw HTML
        raw_file = DATA_FOLDER / "scheme_detail_raw.html"
        raw_file.write_text(response.text, encoding="utf-8")

        if "scheme_details.php" not in response.url.lower():

            print("\nWARNING: Scheme detail page redirected.")
            print("Individual scheme data was not confirmed.")
            return

        soup = BeautifulSoup(response.text, "lxml")

        for element in soup(["script", "style", "noscript", "iframe"]):
            element.decompose()

        title = (
            soup.title.get_text(strip=True)
            if soup.title else "No title found"
        )

        content = soup.find("main") or soup.body or soup

        page_text = content.get_text(
            separator="\n",
            strip=True
        )

        data = {
            "scheme_name": SCHEME_NAME,
            "source_url": response.url,
            "page_title": title,
            "scheme_details": page_text
        }

        output_file = DATA_FOLDER / "scheme_detail.json"

        with open(output_file, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)

        print("\nScheme details saved:", output_file)
        print("\n========== PAGE TITLE ==========")
        print(title)

        print("\n========== SCHEME CONTENT ==========")
        print(page_text[:3000])

    except requests.RequestException as error:

        print("\nRequest failed:", error)


# ==========================================
# MAIN FUNCTION
# ==========================================

def main():

    session = create_session()

    detail_url = find_scheme_link(session)

    if detail_url:
        fetch_scheme_details(session, detail_url)


if __name__ == "__main__":
    main()
