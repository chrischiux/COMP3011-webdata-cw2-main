import requests
from bs4 import BeautifulSoup
# import requests_cache
import json
import time
import re
from collections import defaultdict

base_url = "https://quotes.toscrape.com"
politeness_window = 6
pattern = r'\b\w{3,}\b'
visited_urls = set()
freq_index = defaultdict(lambda: defaultdict(int))
positional_index = defaultdict(lambda: defaultdict(list))
url_index = defaultdict(str)
session = requests.Session()
# session = requests_cache.CachedSession('quotes_cache')

def build():
    global freq_index, positional_index, url_index, visited_urls
    visited_urls = set()
    freq_index = defaultdict(lambda: defaultdict(int))
    positional_index = defaultdict(lambda: defaultdict(list))
    url_index = defaultdict(str)
    crawl(base_url)
    with open("freq_index.json", 'w') as f:
        json.dump(freq_index, f, indent=4)
    with open("pos_index.json", 'w') as f:
        json.dump(positional_index, f, indent=4)
    with open("url_index.json", 'w') as f:
        json.dump(url_index, f, indent=4)

def crawl(url):
    if url in visited_urls:
        return
    print(f"Crawling: {url}")
    try:
        response = session.get(url)
        if response.status_code != 200:
            print(f"Failed to fetch {url}: status code {response.status_code}")
            return
        visited_urls.add(url)
        soup = BeautifulSoup(response.text, 'html.parser')
        # store URL in index
        pageID = len(url_index)
        url_index[pageID] = url
        # process page
        process_page(pageID, soup)

        # Extract all links
        links = soup.find_all('a')
        for link in links:
            href = link.get('href')
            if not href:
                continue

            # extend relative URL
            if href == '/':
                continue
            if href.startswith('/'):
                next_url = base_url + href
            elif href.startswith(base_url):
                next_url = href
            else:
                continue

            if next_url not in visited_urls:
                print("Completed, waiting for politeness window...")
                time.sleep(politeness_window)
                crawl(next_url)
    except Exception as e:
        print(f"Error crawling {url}: {e}")

def process_page(pageID, soup):
    text = soup.body.get_text()
    if not text:
        return

    text = text.lower()
    words = re.findall(pattern, text)
    for position, word in enumerate(words):
        freq_index[word][pageID] += 1
        positional_index[word][pageID].append(position)


def load():
    global freq_index, positional_index, url_index
    with open("freq_index.json", 'r') as f:
        freq_index = defaultdict(lambda: defaultdict(int), json.load(f))
    with open("pos_index.json", 'r') as f:
        positional_index = defaultdict(lambda: defaultdict(list), json.load(f))
    with open("url_index.json", 'r') as f:
        url_index = defaultdict(str, json.load(f))
    print("Index loaded successfully.")


def print_index(word):
    word = word.split()
    if len(word) > 1:
        print("Only index of one word can be printed at a time.")
        return
    else:
        word = word[0]
    if word not in positional_index:
        print("No occurrences found.")
        return
    print(f"Inverted index for '{word}':")
    for pageID, freq in freq_index[word].items():
        print(f"{url_index[pageID]}")
        print(f"  Frequency: {freq}")
        print(f"  Positions: {positional_index[word][pageID]}")



def find_query(query):
    query_list = query.lower()
    query_list = re.findall(pattern, query_list)
    if not query_list:
        print("Invalid query provided. (words < 3 characters are ignored)")
        return

    potential_pages = set.union(*[set(positional_index[word].keys()) for word in query_list])

    # check for empty results
    if len(potential_pages) == 0:
        print("No pages found.")
        return
    else:
        print("Looking for '", " ".join(query_list), "' (words < 3 characters are ignored)")

    # find exact phrase match
    exact_flag = False
    print("--- exact phrase match pages ---")
    for query_length in range(len(query_list), 1, -1):
        temp = []

        for i in range(0, len(query_list) - query_length + 1):
            sub_string = query_list[i:i+query_length]
            processed_pages = []
            for pageID in potential_pages:
                # check for exact match
                try:
                    starting_pos = positional_index[sub_string[0]][pageID]
                except KeyError:
                    continue
                for position in starting_pos:
                    complete_flag = True
                    for j, word in enumerate(sub_string):
                        if j == 0: continue
                        try:
                            pos_list = positional_index[word][pageID]
                        except KeyError:
                            complete_flag = False
                            break
                        if position+j not in pos_list:
                            complete_flag = False
                            break
                    if complete_flag:
                        processed_pages.append(pageID)
                        break
            temp.extend(processed_pages)
            potential_pages = potential_pages - set(processed_pages)

        # Rank pages
        if len(temp) != 0:
            exact_flag = True
            print(f"Pages with {query_length} word phrase match:")
        print_results(temp, query_list)

    if not exact_flag:
        print("No exact phrase match found.")


    # term matching
    print("--- non-exact phrase match pages ---")
    results = []
    for pageID in potential_pages:
        counter = 0
        for word in query_list:
            pages = freq_index[word].keys()
            if pageID in pages:
                counter += 1
        results.append((counter, pageID))
    for i in range(len(query_list), 0, -1):
        # Get pages with counter = i
        to_rank = [pageID for counter, pageID in results if counter == i]
        if len(to_rank) > 0:
            print(f"Pages containing {i}/{len(query_list)} words:")
            print_results(to_rank, query_list)

def print_results(pages, query):
    results = []
    for pageID in pages:
        occurrences = 0
        for word in query:
            try:
                occurrences += freq_index[word][pageID]
            except KeyError:
                pass
        results.append((occurrences, pageID))
    results.sort(reverse=True)
    for occurrences, pageID in results:
        print(f"{url_index[pageID]} - {occurrences} word occurrences")

def main():

    print("Welcome to the Quotes Search Tool!")
    print("Available commands:")
    print("  build - Crawl the website and build the search index")
    print("  load - Load the search index from file")
    print("  print <word> - Print the inverted index for a word")
    print("  find <query> - Find pages containing the query words")
    print("  exit - Exit the program")

    while True:
        command = input("\nEnter command: ").strip()

        if not command:
            continue

        parts = command.lower().split(maxsplit=1)
        cmd = parts[0]

        if cmd == "exit":
            print("Goodbye!")
            break

        elif cmd == "build":
            build()

        elif cmd == "load":
            load()

        elif cmd == "print":
            if len(parts) != 2:
                print("Usage: print <word>")
                continue
            print_index(parts[1])

        elif cmd == "find":
            if len(parts) < 2:
                print("Usage: find <query>")
                continue
            find_query(parts[1])
            

        else:
            print(f"Unknown command: {cmd}")
            print("Available commands: build, load, print, find, exit")


if __name__ == "__main__":
    main()