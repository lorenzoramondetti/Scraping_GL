<div align="center">
  <h1>🔎 Guideline Extractor</h1>
  <p><b>Open Source Desktop Software to automate the extraction of Clinical Guidelines from Trip Database, ECRI, and Guideline Central.</b></p>
  
  ![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)
  ![License](https://img.shields.io/badge/License-MIT-green.svg)
  ![OS](https://img.shields.io/badge/OS-Windows-blue)
  ![UI](https://img.shields.io/badge/UI-CustomTkinter-blueviolet)

</div>

---

## 📖 Description

This desktop application, featuring a modern and intuitive graphical user interface (GUI), allows you to systematically and automatically extract data (Title, Year, Organization, and Link) from search results across the world's leading guideline databases:
- **Trip Database**
- **ECRI Guidelines Trust**
- **Guideline Central**

The extracted results are meticulously cleaned, **automatically deduplicated**, and saved into a convenient CSV or Excel file (`.csv`, `.xlsx`). The CSV export uses PubMed's standard format, making it fully compatible and immediately ready for import into **Rayyan** or other systematic review tools, completely bypassing the tedious manual copy-pasting process.

---

## 🚀 How to Launch on Windows

1. **Requirements**: Make sure you have [Python](https://www.python.org/downloads/) installed on your computer. During the Python installation, do not forget to check the **"Add python.exe to PATH"** box.
2. **Setup**: Download this repository (`Code -> Download ZIP` or by cloning it with Git) and extract the folder to your desktop.
3. **Launch**: Double-click the `run.bat` executable file. The very first time it runs, it will automatically download and install all necessary graphical libraries and parsers onto your system. On subsequent runs, the interface will launch instantly.

---

## 🛡️ The Bulletproof Method: Bypassing Site Blocks

Medical databases use strict anti-bot protections (Cloudflare, CAPTCHAs) or require user authentication.
To guarantee **100% error-free extraction**, our program strictly processes web pages that **you** have visually loaded and saved on your computer using a "page freezing" approach (DOM Caching).

Getting the correct HTML requires an essential browser extension, given how modern Single Page Applications (Angular/React) like ECRI or Guideline Central are built.

### 🔌 The Mandatory Browser Extension: SingleFile
Be sure to install **[SingleFile](https://chrome.google.com/webstore/detail/singlefile/mpiodijhokgodhhofbcjdecpffjipkle)** (free for Chrome, Edge, or Firefox). The standard right-click -> "Save As..." will only save an empty page shell. SingleFile, when its icon is clicked, will perfectly freeze the page exactly as your eyes see it before downloading.

---

## 📚 Extraction Instructions (for each database)

### 📌 Trip Database
This database allows you to load `N` simultaneous HTML files, which the software will automatically merge into a single Excel file.
1. Perform your search on [Trip Database](https://www.tripdatabase.com/).
2. From the left menu, select the **"Guidelines"** filter.
3. *Optional*: Filter by Year Range as well. 
4. Ensure the sorting option (Display options in the top right) is set to **By Date**! (it defaults to Trip Score).
5. Trip divides results into pages (max 100 per page). Load page 1 -> click **SingleFile** to download. Go to next (page 2) -> click **SingleFile**. Repeat until you have secured all necessary HTML files.
6. In the software: use **"Browse HTML files..."** to select all of them at once, then press **EXTRACT AND SAVE TO EXCEL**.

### 📌 ECRI Guidelines Trust
1. Perform your search on [ECRI](https://guidelines.ecri.org/).
2. Scroll down and, in the **'Results per page'** dropdown, select **'All Results'**.
3. Scroll all the way to the very bottom of the page to ensure the server feeds you all the remaining results.
4. Click the **SingleFile** extension to download the massive complete HTML file.
5. Load that single file into the program to export it to Excel.

### 📌 Guideline Central
1. Perform your search on [Guideline Central](https://www.guidelinecentral.com/guidelines/).
2. Apply the required sidebar filters (e.g., publication date).
3. Keep scrolling down the page and repeatedly click the large **"Load More Results"** button until absolutely all documents are loaded and visible on the screen.
4. Click the **SingleFile** extension icon to save.
5. Extract using this software.

---

## 📁 Repository Architecture

- `main_gui.py`: The heart of the graphical interface, generated with the modern *CustomTkinter* package.
- `estrattore.py`: Legacy script for interacting with extraction engines on older original PDF layouts. *(Optional)*.
- `run.bat`: A convenient bootloader for Windows users to check requirements and launch directly.
- `requirements.txt`: List of virtual libraries (`customtkinter`, `beautifulsoup4`, `requests`, `pandas`, `openpyxl`).
- `/scrapers/`:
  - `ecri.py`: Module specialized in parsing the DOM abstract tree and deduplication logic for the ECRI Institute.
  - `guideline_central.py`: Card mapping and deduplication logic for Guideline Central.
  - `trip_database.py`: Universal crawler engine leveraging heuristics (nested parent-node searches for metadata), highly resilient against bulletproof front-end redesigns by Trip.

---

## ⚠️ Disclaimer
This tool acts as an automatic DOM string scanner strictly aimed at the classification of trials/guidelines. It is not medical software, nor does it provide, in any form, suggestions, consultations, or guarantees regarding the medical utility of the links outputted in the exported files. Total responsibility for the scientific or academic review lays strictly with the researcher, not with the software.

---

## ⚖️ License
Released under the MIT License. You are free and warmly encouraged to fork it and add custom scrapers (e.g., PubMed, Cochrane, etc.).
