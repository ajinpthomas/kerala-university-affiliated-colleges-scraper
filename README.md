# Kerala University Affiliated Colleges – Web Scraping & Analysis

A beginner-friendly Python web scraping, data cleaning, and exploratory data analysis (EDA) project extracting information about colleges affiliated with the **University of Kerala**.

## Project Structure

```text
kerala_university_scraping_project/
├── data/
│   └── raw_colleges_data.csv                     # Raw extracted dataset (for offline testing)
├── Kerala_University_Web_Scraping_Project.ipynb  # Complete Jupyter Notebook (Sections 1–6)
├── scraper.py                                    # Modular standalone Python scraper script
├── kerala_university_colleges_cleaned.csv        # Cleaned & validated final CSV dataset
├── requirements.txt                              # Python dependencies
├── .gitignore                                    # Git ignore rules
└── README.md                                     # Project documentation
```

## Quick Start

1. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux/macOS:
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the scraper script:**
   ```bash
   python scraper.py
   ```

4. **Open the Jupyter Notebook:**
   ```bash
   jupyter notebook Kerala_University_Web_Scraping_Project.ipynb
   ```

## Uploading to GitHub

```bash
git init
git add .
git commit -m "Add Kerala University affiliated colleges web scraping project"
git branch -M main
git remote add origin https://github.com/<your-username>/kerala-university-web-scraping.git
git push -u origin main
```
