import os
import re
import cv2
import numpy as np
import pandas as pd
import requests


def analyze_image(image_path):
    img = cv2.imread(image_path)
    if img is None:
        return None, None

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    brightness = np.mean(gray)

    if brightness < 80:
        style = "Dark/Hardcore"
    elif brightness > 180:
        style = "Bright/Casual"
    else:
        style = "Neutral"

    return brightness, style


if not os.path.exists("covers"):
    os.makedirs("covers")

df = pd.read_csv("merged_data.csv")
top_games = df.head(30).copy()

top_games["brightness"] = 0.0
top_games["visual_style"] = ""

for index, row in top_games.iterrows():
    game_link = str(row["Link"])
    if "/app/" not in game_link:
        continue

    raw_title = str(row["Title"])
    clean_title = re.sub(r"[^\w\s-]", "", raw_title).strip()
    clean_title = clean_title.replace(" ", "_")
    file_path = f"covers/{clean_title}.jpg"

    try:
        appid = game_link.split("/app/")[1].split("/")[0]
        img_url = f"https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/{appid}/header.jpg"

        res = requests.get(img_url, timeout=10)
        with open(file_path, "wb") as f:
            f.write(res.content)
    except Exception:
        continue

    bright, style = analyze_image(file_path)

    if bright is not None:
        top_games.at[index, "brightness"] = bright
        top_games.at[index, "visual_style"] = style

top_games.to_csv("steam_games_with_visual_data.csv", index=False)
print("30款遊戲處理完畢")

for index, row in top_games.iterrows():
    raw_title = str(row["Title"])
    clean_title = re.sub(r"[^\w\s-]", "", raw_title).strip().replace(" ", "_")
    file_path = f"covers/{clean_title}.jpg"

    if os.path.exists(file_path):
        img = cv2.imread(file_path)

        img = cv2.resize(img, (0, 0), fx=2, fy=2)

        style_text = str(row["visual_style"])
        bright_text = f"Brightness: {row['brightness']:.1f}"

        cv2.putText(
            img,
            f"{style_text} | {bright_text}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2,
        )
        cv2.imshow("Steam Cover Viewer", img)

        while True:
            key = cv2.waitKey(0) & 0xFF
            if key == ord("s"):
                break
            elif key == ord("q"):
                cv2.destroyAllWindows()
                exit()

cv2.destroyAllWindows()