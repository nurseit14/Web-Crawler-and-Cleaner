# Web Crawler and Cleaner

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![LangChain](https://img.shields.io/badge/LangChain-Enabled-green)
![Qwen Model](https://img.shields.io/badge/Model-qwen--max-orange)
![License](https://img.shields.io/badge/License-MIT-purple)

Welcome to the **Qwen Web URL Agent**! This project is an intelligent web scraping and research assistant powered by LangChain and the Tongyi Qwen (`qwen-max`) large language model. The agent can dynamically search, scrape, clean, and sort information from the web while interactively communicating with the user.

> **Note on Outputs & Visuals:** I have uploaded the project files to this repository, but please note that **the dataset has not been uploaded**, and **I did not upload screenshots** of the execution.

---

## Features

The system uses a robust tool-calling agent equipped with several specialized tools:

- **ScrapeWebsiteTool (`scrape_website`)**: Fetches and extracts clean text content from any given URL using `requests`, `requests-html`, and `playwright` for JavaScript rendering support.
- **HumanInputTool (`ask_human_for_url`)**: An interactive fallback mechanism. If the agent needs a URL but the user didn't provide one, it will halt and ask the user directly in the console.
- **CleanTextTool (`clean_text`)**: Post-processes scraped data by trimming whitespace, collapsing spaces, dropping extremely short lines, and normalizing quotes.
- **SortLinesTool (`sort_lines`)**: Capable of sorting cleaned text alphabetically (ascending or descending) to organize results.
- **SaveResultsTool (`save_results`)**: Dumps processed outputs to the disk as JSON, appending as `.jsonl` or overwriting a single `.json` file for persistence and later analysis.

---

## 📁 Project Structure

```bash
📦 qwen_url_agent
 ┣ 📂 tools                 # Custom LangChain Tools for processing
 ┃ ┣ 📜 __init__.py         # Package initialization
 ┃ ┣ 📜 human_input_tool.py # Prompts human via CLI for missing URLs
 ┃ ┣ 📜 save_results_tool.py# Persists tool-chain outputs to JSON
 ┃ ┣ 📜 search_tool.py      # Contains CleanTextTool and SortLinesTool
 ┃ ┗ 📜 web_crawler_tool.py # Scrapes web, rendering JS via Playwright/Requests-HTML
 ┣ 📜 .env                  # Environment Variables (Ignored in VCS)
 ┣ 📜 main.py               # Main agent execution loop and LLM initialization
 ┣ 📜 requirements.txt      # Python dependencies
 ┗ 📜 README.md             # This file!
```

---

## 🛠️ Prerequisites & Installation

To run this agent locally, make sure you have Python 3.8+ installed.

1. **Clone the repository** (or download the files).
2. **Install the dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   *(Optional)* If you plan to use Playwright for heavy JavaScript rendering, also run:
   ```bash
   playwright install
   ```
3. **Set up Environment Variables**:
   Create a `.env` file in the root directory and add your DashScope API key:
   ```env
   DASHSCOPE_API_KEY=your_dashscope_api_key_here
   ```

---

## Usage

Simply run the `main.py` entry point:

```bash
python main.py
```

You'll see the initialization message:
> `Web Scraping Agent — Will ask you for URLs!`

**Example Queries:**
- *"Summarize this site"* (The agent will prompt you for the unprovided URL)
- *"Read https://example.com for me and clean the text"*
- *"Scrape https://example.com, sort the lines, and save the results inside my outputs folder"*

Type `quit`, `exit`, or `q` to terminate the sequence.

---

## Contributing & Disclaimer

As mentioned above, the repository focuses on the logic and underlying orchestrator. Real-world datasets and terminal screenshots have purposefully been excluded. Feel free to fork the repository, enhance the cleaning logic, add additional search layers (e.g., using `GoogleSerperAPIWrapper` initialized in `search_tool.py`), or implement new functionalities!
