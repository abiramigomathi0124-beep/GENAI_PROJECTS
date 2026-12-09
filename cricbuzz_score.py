
from playwright.sync_api import sync_playwright
import re

print("Starting Cricbuzz Live Score Extractor...")

with sync_playwright() as p:

    # STEP 1: Launch browser
    browser = p.chromium.launch(headless=False)

    page = browser.new_page(
        viewport={"width": 1366, "height": 900}
    )

    # STEP 2: Open Cricbuzz Live Scores
    page.goto(
        "https://www.cricbuzz.com/cricket-match/live-scores",
        wait_until="domcontentloaded",
        timeout=60000
    )

    page.wait_for_timeout(3000)

    # STEP 3: Find the first live match
    match_links = page.locator(
        'a[href*="/live-cricket-scores/"]'
    )

    selected_url = None
    selected_name = None

    for i in range(match_links.count()):

        link = match_links.nth(i)

        if not link.is_visible():
            continue

        href = link.get_attribute("href")
        name = link.inner_text().strip()

        if href and name:
            selected_url = href
            selected_name = name
            break

    if not selected_url:
        raise Exception("No live match found!")

    if selected_url.startswith("/"):
        selected_url = "https://www.cricbuzz.com" + selected_url

    print("\nSelected Match:", selected_name)
    print("Match URL:", selected_url)

    # STEP 4: Extract Match ID
    match_id_search = re.search(
        r'/live-cricket-scores/(\d+)',
        selected_url
    )

    if not match_id_search:
        raise Exception("Could not identify match ID!")

    match_id = match_id_search.group(1)

    print("Match ID:", match_id)

    # STEP 5: Open selected match
    page.goto(
        selected_url,
        wait_until="domcontentloaded",
        timeout=60000
    )

    page.wait_for_timeout(3000)

    # STEP 6: Take screenshot
    page.screenshot(
        path="live_match_scorecard.png",
        full_page=True
    )

    print("\nScreenshot saved!")

    # STEP 7: Fetch live score data
    api_url = (
        f"https://www.cricbuzz.com/api/mcenter/comm/{match_id}"
    )

    response = page.request.get(api_url)

    if response.status != 200:
        raise Exception(
            f"Score request failed: {response.status}"
        )

    data = response.json()

    # STEP 8: Find miniscore in JSON
    def find_miniscore(obj):

        if isinstance(obj, dict):

            if isinstance(obj.get("miniscore"), dict):
                return obj["miniscore"]

            for value in obj.values():
                result = find_miniscore(value)

                if result is not None:
                    return result

        elif isinstance(obj, list):

            for item in obj:
                result = find_miniscore(item)

                if result is not None:
                    return result

        return None

    miniscore = find_miniscore(data)

    # STEP 9: Print live score
    print("\n========== LIVE CRICKET SCORE ==========")

    if miniscore:

        team = miniscore.get("batTeam", {})

        team_name = team.get("teamName", "Batting Team")
        runs = team.get("teamScore")
        wickets = team.get("teamWkts")
        overs = miniscore.get("overs")
        run_rate = miniscore.get("currentRunRate")

        if runs is not None and wickets is not None:

            print(f"{team_name}: {runs}/{wickets}")

            if overs is not None:
                print(f"Overs: {overs}")

            if run_rate is not None:
                print(f"Run Rate: {run_rate}")

        else:
            print("Score details are missing.")

    else:
        print("Live score data not found.")
        print("The API response structure may have changed.")

    print("\nScreenshot: live_match_scorecard.png")
    print("Automation completed!")

    browser.close()
