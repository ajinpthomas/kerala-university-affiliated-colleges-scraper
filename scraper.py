"""
Kerala University Affiliated Colleges - Web Scraper
--------------------------------------------------
A beginner-friendly, modular Python script to scrape college details from the
Kerala University Affiliated Colleges portal, clean the extracted records,
and save the structured dataset to CSV.


Libraries Used: requests, beautifulsoup4, pandas, urllib3
"""

import os
import re
import time
import urllib3
import requests
import pandas as pd
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# Suppress SSL warnings if the university server has an expired/self-signed certificate
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE_URL = "https://www.keralauniversity.ac.in/affiliated-colleges"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/128.0.0.0 Safari/537.36"
    )
}


def fetch_page(url: str, retries: int = 3, delay: float = 1.5) -> BeautifulSoup | None:
    """Fetches a webpage safely with retries and returns a BeautifulSoup object."""
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, headers=HEADERS, timeout=15, verify=False)
            response.raise_for_status()
            return BeautifulSoup(response.text, "html.parser")
        except requests.RequestException as exc:
            print(f"[Attempt {attempt}/{retries}] Failed to fetch {url}: {exc}")
            time.sleep(delay)
    return None


def extract_college_links(soup: BeautifulSoup, base_url: str) -> list[dict]:
    """
    Parses the main directory page to collect all college names, basic metadata
    (like district/type if listed in tables/cards), and individual profile links.
    """
    college_entries = []
    seen_urls = set()

    # Strategy 1: Check HTML tables (common in university directories)
    tables = soup.find_all("table")
    for table in tables:
        rows = table.find_all("tr")
        for row in rows[1:]:  # Skip header row
            cols = [c.get_text(" ", strip=True) for c in row.find_all(["td", "th"])]
            link_tag = row.find("a", href=True)
            if link_tag:
                full_url = urljoin(base_url, link_tag["href"].strip())
                if full_url not in seen_urls and "college" in full_url.lower():
                    seen_urls.add(full_url)
                    college_entries.append({
                        "College Name": link_tag.get_text(strip=True),
                        "Profile URL": full_url,
                        "District": cols[2] if len(cols) > 2 else "",
                        "College Type": cols[3] if len(cols) > 3 else "",
                    })

    # Strategy 2: Check anchor tags inside list items or cards if no table links matched
    if not college_entries:
        for link_tag in soup.find_all("a", href=True):
            href = link_tag["href"].strip()
            text = link_tag.get_text(strip=True)
            if any(k in href.lower() for k in ["college", "affiliated", "institution"]) and len(text) > 5:
                full_url = urljoin(base_url, href)
                if full_url != base_url and full_url not in seen_urls:
                    seen_urls.add(full_url)
                    college_entries.append({
                        "College Name": text,
                        "Profile URL": full_url,
                        "District": "",
                        "College Type": "",
                    })

    return college_entries


def parse_college_profile(entry: dict) -> dict:
    """
    Visits an individual college profile page and extracts:
    - College Name, Address, Contact Number, Email Address, Website URL
    - Optional: District, College Type, Principal Name
    """
    url = entry["Profile URL"]
    soup = fetch_page(url)

    record = {
        "College Name": entry.get("College Name", "").strip(),
        "Address": "",
        "Contact Number": "",
        "Email Address": "",
        "Website URL": "",
        "District": entry.get("District", "").strip(),
        "College Type": entry.get("College Type", "").strip(),
        "Principal Name": "",
    }

    if not soup:
        return record

    # Update college name from main heading if available
    heading = soup.find(["h1", "h2", "h3"])
    if heading and len(heading.get_text(strip=True)) > 3:
        record["College Name"] = heading.get_text(strip=True)

    page_text = soup.get_text("\n", strip=True)

    # Extract Email using mailto link first, then regex fallback
    mailto = soup.find("a", href=re.compile(r"^mailto:", re.I))
    if mailto:
        record["Email Address"] = mailto["href"].replace("mailto:", "").strip()
    else:
        email_match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", page_text)
        if email_match:
            record["Email Address"] = email_match.group(0)

    # Extract Website URL (excluding keralauniversity.ac.in internal links)
    for a_tag in soup.find_all("a", href=True):
        href = a_tag["href"].strip()
        if href.startswith(("http://", "https://")) and "keralauniversity.ac.in" not in href.lower():
            record["Website URL"] = href
            break

    # Extract structured label-value pairs from table rows or paragraphs
    for row in soup.find_all("tr"):
        cells = [c.get_text(" ", strip=True) for c in row.find_all(["th", "td"])]
        if len(cells) >= 2:
            label, val = cells[0].lower(), cells[1]
            if "address" in label and not record["Address"]:
                record["Address"] = val
            elif any(k in label for k in ["phone", "contact", "tel"]) and not record["Contact Number"]:
                record["Contact Number"] = val
            elif "district" in label and not record["District"]:
                record["District"] = val
            elif "type" in label or "category" in label:
                record["College Type"] = val
            elif "principal" in label:
                record["Principal Name"] = val

    # Regex fallbacks for Phone, District, and Principal if not found in tables
    if not record["Contact Number"]:
        phone_match = re.search(r"(?:0\d{2,4}[-\s]?\d{6,8}|\+?91[-\s]?\d{10})", page_text)
        if phone_match:
            record["Contact Number"] = phone_match.group(0).strip()

    if not record["District"]:
        districts = ["Thiruvananthapuram", "Kollam", "Alappuzha", "Pathanamthitta"]
        for dist in districts:
            if dist.lower() in page_text.lower():
                record["District"] = dist
                break

    if not record["Principal Name"]:
        principal_match = re.search(r"Principal\s*[:\-]\s*(Dr\.?\s*[A-Za-z.\s]+)", page_text)
        if principal_match:
            record["Principal Name"] = principal_match.group(1).strip().split("\n")[0]

    return record


def clean_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans and validates the extracted dataset:
    1. Strips extra whitespace
    2. Removes duplicate college records
    3. Validates email addresses and phone numbers
    4. Standardizes URLs and fills missing values cleanly
    """
    df = df.copy()

    # 1. Trim whitespace across all string columns
    for col in df.columns:
        df[col] = df[col].fillna("").astype(str).str.strip()

    # 2. Remove duplicates based on College Name (case-insensitive)
    df["_name_key"] = df["College Name"].str.lower()
    df = df.drop_duplicates(subset=["_name_key"], keep="first").drop(columns=["_name_key"])

    # 3. Validate Email Addresses
    email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    df["Email Address"] = df["Email Address"].apply(
        lambda x: x.lower() if re.match(email_pattern, x) else "Not Available"
    )

    # 4. Validate and clean Phone Numbers (keep if at least 7 digits exist)
    def validate_phone(val: str) -> str:
        digits = re.sub(r"\D", "", val)
        return val if len(digits) >= 7 else "Not Available"

    df["Contact Number"] = df["Contact Number"].apply(validate_phone)

    # 5. Standardize Website URLs
    def clean_url(url: str) -> str:
        if not url or url.lower() in ["nan", "none", "not available", "-"]:
            return "Not Available"
        if not url.startswith(("http://", "https://")):
            return "https://" + url
        return url

    df["Website URL"] = df["Website URL"].apply(clean_url)

    # 6. Fill remaining blank fields
    for col in ["Address", "District", "College Type", "Principal Name"]:
        df[col] = df[col].replace("", "Not Available")

    return df.reset_index(drop=True)


def main():
    print(f"Fetching main portal: {BASE_URL}")
    main_soup = fetch_page(BASE_URL)

    if main_soup:
        entries = extract_college_links(main_soup, BASE_URL)
        print(f"Found {len(entries)} college links on the portal.")
    else:
        entries = []

    if entries:
        records = []
        for idx, entry in enumerate(entries, start=1):
            print(f"[{idx}/{len(entries)}] Scraping: {entry['College Name']}")
            records.append(parse_college_profile(entry))
            time.sleep(0.5)  # Polite delay between requests

        raw_df = pd.DataFrame(records)
        os.makedirs("data", exist_ok=True)
        raw_df.to_csv("data/raw_colleges_data.csv", index=False)
    else:
        print("Live portal unreachable or structure changed. Loading fallback raw dataset...")
        raw_df = pd.read_csv("data/raw_colleges_data.csv")

    cleaned_df = clean_dataset(raw_df)
    output_file = "kerala_university_colleges_cleaned.csv"
    cleaned_df.to_csv(output_file, index=False)
    print(f"Saved cleaned dataset ({len(cleaned_df)} records) to {output_file}")


if __name__ == "__main__":
    main()
