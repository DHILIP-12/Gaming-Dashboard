import pandas as pd
import random
from datetime import datetime, timedelta

# -------------------------------
# Setup
# -------------------------------
NUM_USERS = 300

games = [
    "Battle Arena",
    "Racing Pro",
    "Zombie Attack",
    "Space Shooter",
    "Puzzle Master"
]

sources = ["organic", "ads", "referral", "direct"]
devices = ["mobile", "desktop"]

start_date = datetime(2026, 4, 1)
end_date = datetime(2026, 4, 30)
dates = pd.date_range(start=start_date, end=end_date)

records = []

# -------------------------------
# Behavior probabilities
# -------------------------------
def get_prob(source, device):
    view_p = 0.8
    play_p = 0.6
    start_p = 0.9
    complete_p = 0.7

    # source effect
    if source == "ads":
        play_p *= 0.8
    elif source == "organic":
        play_p *= 1.1

    # device effect
    if device == "mobile":
        complete_p *= 0.85
    else:
        complete_p *= 1.1

    return view_p, play_p, start_p, complete_p

# -------------------------------
# Generate Data
# -------------------------------
for i in range(NUM_USERS):
    user = f"U{str(i).zfill(3)}"

    source = random.choice(sources)
    device = random.choice(devices)
    game = random.choice(games)

    visit_date = random.choice(dates)

    # Visit
    records.append([visit_date, user, game, "visit", source, device, 0])

    view_p, play_p, start_p, complete_p = get_prob(source, device)

    # View game
    if random.random() < view_p:
        records.append([visit_date, user, game, "view_game", source, device, 0])

    # Play click
    if random.random() < play_p:
        records.append([visit_date, user, game, "play_click", source, device, 0])

        # Session start
        if random.random() < start_p:
            start_time = random.randint(5, 20)
            records.append([visit_date, user, game, "session_start", source, device, start_time])

            # Session complete
            if random.random() < complete_p:
                complete_time = start_time + random.randint(5, 30)
                records.append([visit_date, user, game, "session_complete", source, device, complete_time])

# -------------------------------
# Save Data
# -------------------------------
df = pd.DataFrame(records, columns=[
    "date", "user_id", "game", "event",
    "source", "device", "session_time"
])

df.to_csv("gaming_pipeline_data.csv", index=False)

print("Gaming dataset generated.")