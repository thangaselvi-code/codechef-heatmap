
import json
import urllib.request
from datetime import date, timedelta
from html import escape

# 1. CodeChef profile details
USERNAME = "thanga_selvi"

API_URL = (
    "https://codechef-stats.tashif.codes/heatmap/"
    + USERNAME
)

# 2. Retrieve CodeChef activity data
request = urllib.request.Request(
    API_URL,
    headers={"User-Agent": "CodeChef-Heatmap"}
)

with urllib.request.urlopen(request, timeout=30) as response:
    result = json.loads(response.read().decode("utf-8"))

if result.get("status") != 200:
    raise ValueError("Could not retrieve CodeChef activity")

# 3. Read daily submission records
data = result.get("data", {})

records = (
    data.get("dailyContributions")
    or result.get("heatMap")
    or result.get("dailyContributions")
    or result.get("heatmap")
    or []
)

activity = {}

for item in records:
    day = item["date"]
    count = int(item.get("count", item.get("value", 0)))
    activity[day] = count

print("Total records received:", len(records))
print("Active dates found:", len(activity))
print("First 10 records:", sorted(activity.items())[:10])
print("Last 10 records:", sorted(activity.items())[-10:])
print("Total submissions:", sum(activity.values()))

if not activity:
    raise ValueError("No daily activity records found")

# 4. Create the calendar
today = date.today()
start = today - timedelta(days=364)

# Align the calendar to Monday
start -= timedelta(days=start.weekday())

cell = 13
gap = 4
left = 45
top = 35

weeks = ((today - start).days // 7) + 1
width = left + weeks * (cell + gap) + 10
height = top + 7 * (cell + gap) + 35

svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" '
    f'width="{width}" height="{height}" '
    f'viewBox="0 0 {width} {height}">',
    '<rect width="100%" height="100%" fill="#ffffff"/>',
    '<text x="5" y="18" font-size="13" '
    'font-family="Arial" fill="#333">'
    f'{escape(USERNAME)} - CodeChef Submissions'
    '</text>'
]

# 5. Draw each day's square
for day_number in range((today - start).days + 1):
    current = start + timedelta(days=day_number)
    day_key = current.isoformat()
    count = activity.get(day_key, 0)

    if count == 0:
        color = "#ebedf0"
    elif count < 5:
        color = "#9be9a8"
    elif count < 15:
        color = "#40c463"
    elif count < 30:
        color = "#30a14e"
    else:
        color = "#216e39"

    week = day_number // 7
    weekday = day_number % 7

    x = left + week * (cell + gap)
    y = top + weekday * (cell + gap)

    svg.append(
        f'<rect x="{x}" y="{y}" '
        f'width="{cell}" height="{cell}" '
        f'rx="2" fill="{color}">'
        f'<title>{day_key}: {count} submissions</title>'
        '</rect>'
    )

# 6. Finish and save the heatmap
svg.append('</svg>')

with open("heatmap.svg", "w", encoding="utf-8") as file:
    file.write("\n".join(svg))

print("CodeChef heatmap created successfully!")
