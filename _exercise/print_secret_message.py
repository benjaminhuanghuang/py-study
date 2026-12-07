import requests
from bs4 import BeautifulSoup


def fetch_cells(url):
    """Download the published Google Doc and return a list of (x, y, char)."""
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    cells = []
    for row in soup.find("table").find_all("tr"):
        cols = [td.get_text(strip=True) for td in row.find_all("td")]
        if len(cols) != 3:
            continue
        x_text, ch, y_text = cols  # column order: x, Character, y
        if not (x_text.isdigit() and y_text.isdigit()):
            continue  # skip the header row
        cells.append((int(x_text), int(y_text), ch))
    return cells


def print_secret_message(url):
    cells = fetch_cells(url)
    if not cells:
        return

    max_x = max(x for x, _, _ in cells)
    max_y = max(y for _, y, _ in cells)

    # grid[y][x]; empty positions are spaces
    grid = [[" "] * (max_x + 1) for _ in range(max_y + 1)]
    for x, y, ch in cells:
        grid[y][x] = ch

    # (0, 0) is the bottom-left, so print from the largest y down to 0
    for y in range(max_y, -1, -1):
        print("".join(grid[y]))


if __name__ == "__main__":
    print_secret_message("https://docs.google.com/document/d/e/2PACX-1vSvM5gDlNvt7npYHhp_XfsJvuntUhq184By5xO_pA4b_gCWeXb6dM6ZxwN8rE6S4ghUsCj2VKR21oEP/pub")