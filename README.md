# Web Crawler, Scraper, & Search Tool
## Introduction
This Python script is developed specificly to indedx and search [quotes.toscrape.com](https://quotes.toscrape.com), with 3 components.
#### Web crawling
- A Depth-First approach is used on hyperlinks discovered.
- Site URLs are stored in an index for reduced storage requirements for later stages.
#### Text scraping
- An inverted index of all words discovered is built and stored in 2 indcies, frequency and positions. 
- Frequency index is used for ranking pages, with pages of higher word frequency given the higher ranking
- Position index is used for searching for consecutive word phrases, where a higher ranking is given

#### Search tool
- The search tool returns results in order of highest to lowest ranking

## User Guide
Dependencies: `requests, beautifulsoup4`

Tested on: Python 3.12

1. launch the tool

`python client.py`

2. Load or build the index 

To load preexisting index: `load`
To build new index: `build`

3. Then print & find commands can be used 

To print inverted index: `print <term>`

To query pages: `find <string>`

> [!NOTE]
>  In the find command, words < 3 characters are ignored, only a-z, 0-9 and underscore are searched. Eg: “I won’t like it” becomes “won like”. 