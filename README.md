Kerala University Affiliated Colleges – Web Scraping Project

Overview

This project collects, cleans, validates, and performs initial exploratory data analysis (EDA) on directory data for colleges affiliated with the University of Kerala from the official affiliated colleges portal (https://www.keralauniversity.ac.in/affiliated-colleges). Using requests, BeautifulSoup, regular expressions, and pandas, the notebook extracts both high-level listing metadata and detailed contact information for all 204 listed colleges, exports the resulting dataset to kerala_colleges_cleaned.csv, and generates initial visualizations.

Project Objectives

Inspect the HTML structure of the Kerala University affiliated colleges directory and individual detail pages.

Extract college records and submit POST requests (collegeCol) via a requests.Session() to retrieve detailed pages.

Parse key fields including college name, address, contact number, email address, website URL, district, establishment year, and college type.

Check for duplicate records, handle missing values, extract clean email/website strings, and validate email formats, phone digit counts, and establishment year ranges.

Export the cleaned dataset to CSV (kerala_colleges_cleaned.csv) and explore distributions across districts and website availability.

Tools & Libraries

Python 3

requests & urllib.parse (urljoin) – HTTP GET/POST requests and URL resolution

BeautifulSoup (bs4) – HTML parsing and DOM inspection

pandas & numpy – Data structuring, quality reporting, and cleaning

re – Pattern matching, field extraction, and email/year validation

tqdm – Progress tracking while scraping all 204 records

matplotlib & seaborn – Data visualizations

Notebook Workflow

Setup & Initial Page Inspection: Imports required libraries, sends a GET request to https://www.keralauniversity.ac.in/affiliated-colleges (HTTP 200, ~601 KB HTML), checks page headings, hyperlinks, pagination links, and raw HTML keywords.

Container & Detail Page Discovery: Identifies 204 div.school-list-item containers and extracts hidden collegeCol form inputs targeting affiliated-college-details via POST requests.

Batch Scraping (scrape_college): Iterates over all 204 college containers with a 1-second delay between requests, combining listing metadata (District, Establishment Year, College Type) with detail-page fields (College Name, Address, Contact Number, Email Address, Website URL).

Data Quality & Cleaning:

Verifies 0 duplicate rows, 0 duplicate College IDs, and 0 duplicate College Names across all 204 records.

Extracts clean email addresses and website URLs using regex.

Validates non-missing email formats (154 valid, 50 missing, 0 invalid non-missing).

Summarizes contact number digit counts (28 missing) and numeric establishment years (197 available across 1866–2024, 7 missing, 0 outside 1800–2026).

Export & Exploratory Data Analysis: Saves kerala_colleges_cleaned.csv and inspects college counts across 4 districts (Thiruvananthapuram: 93, Kollam: 62, Alappuzha: 36, Pathanamthitta: 13) as well as colleges with (166) vs. without (38) website URLs.

Output

kerala_colleges_cleaned.csv: Dataset containing 204 college records with scraped, cleaned, and data-quality columns.

Notes & Limitations

Missingness in Source Data: Several fields have missing values in the scraped output (Address: 79 missing / 38.73%, Email Address: 50 missing / 24.51%, Website URL: 38 missing / 18.63%, Contact Number: 28 missing / 13.73%, Establishment Year: 7 missing / 3.43%).

Environment Specifics: The notebook includes Google Colab helpers (google.colab.files.download) and tqdm.notebook, and relies on live website availability and HTML structure.
