from flask import Flask, jsonify
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)

def clean_text(text: str) -> str:
    """Remove unwanted unicode characters and extra spaces"""
    if not text:
        return ""
    return (
        text.replace(u'\xa0', ' ')   # non-breaking space
            .replace(u'\u2022', '•')  # bullet
            .replace(" ,", ",")       # remove space before commas
            .strip()
    )

def get_recent_matches():
    url = "https://www.cricbuzz.com/cricket-match/live-scores/recent-matches"
    response = requests.get(url)
    soup = BeautifulSoup(response.text, "html.parser")

    listing_tags = soup.find_all("div", class_="cb-mtch-lst cb-col cb-col-100 cb-tms-itm")

    matches = []

    for data in listing_tags:
        frist_Team_Name = second_Team_Name = frist_Team_Score = second_Team_Score = ""

        Match_Between = clean_text(data.find('h3', class_="cb-lv-scr-mtch-hdr inline-block").text)
        series_name = clean_text(data.find('span', class_="text-gray").get_text(" ", strip=True))
        match_time = clean_text(data.find('div', class_="text-gray").get_text(" ", strip=True))

        try:
            team1_tag = data.find_all('div', class_="cb-ovr-flo cb-hmscg-tm-nm")[0]
            frist_Team_Name = clean_text(team1_tag.text.strip())
        except:
            pass

        try:
            team2_tag = data.find_all('div', class_="cb-ovr-flo cb-hmscg-tm-nm")[1]
            second_Team_Name = clean_text(team2_tag.text.strip())
        except:
            pass

        try:
            score1 = data.find_all('div', {'style': 'display:inline-block; width:140px'})[0]
            frist_Team_Score = clean_text(score1.text.strip())
        except:
            pass

        try:
            score2 = data.find_all('div', {'style': 'display:inline-block; width:140px'})[1]
            second_Team_Score = clean_text(score2.text.strip())
        except:
            pass

        try:
            match_status = clean_text(data.find('div', class_="cb-text-complete").text)
        except:
            match_status = ''

        match_url = "https://www.cricbuzz.com/" + data.find('a')['href']

        matches.append({
            "match_between": Match_Between,
            "series": series_name,
            "time": match_time,
            "team1": frist_Team_Name,
            "team1_score": frist_Team_Score,
            "team2": second_Team_Name,
            "team2_score": second_Team_Score,
            "status": match_status,
            "match_url": match_url
        })

    return matches


@app.route('/')
def home():
    return jsonify({"message": "Welcome to Cricbuzz Recent Matches API! Go to /recent-matches"})


@app.route('/recent-matches', methods=['GET'])
def recent_matches():
    matches = get_recent_matches()
    return jsonify(matches)


if __name__ == '__main__':
    app.run(debug=True)
