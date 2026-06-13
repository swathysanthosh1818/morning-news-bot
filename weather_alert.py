import requests
import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime

# ─── CONFIG ──────────────────────────────────────────────────────────────────

CITY            = "Thrissur"
API_KEY         = os.environ["OPENWEATHER_API_KEY"]
EMAIL_SENDER    = os.environ["EMAIL_SENDER"]
EMAIL_PASSWORD  = os.environ["EMAIL_PASSWORD"]
EMAIL_RECIPIENT = os.environ["EMAIL_RECIPIENT"]

# ─── FETCH WEATHER ───────────────────────────────────────────────────────────

def fetch_weather():
    url = f"https://api.openweathermap.org/data/2.5/forecast?q={CITY}&appid={API_KEY}&units=metric"
    res = requests.get(url, timeout=10)

    if res.status_code != 200:
        print(f"❌ Weather API error: {res.status_code} — {res.text}")
        return None

    data = res.json()
    print(f"✅ Weather data fetched for {CITY}")
    return data


# ─── CHECK CONDITIONS ────────────────────────────────────────────────────────

def check_conditions(data):
    alerts = []

    # Get next 24 hours of forecasts (8 x 3hr slots)
    forecasts = data["list"][:8]

    for slot in forecasts:
        temp        = slot["main"]["temp"]
        feels_like  = slot["main"]["feels_like"]
        humidity    = slot["main"]["humidity"]
        weather     = slot["weather"][0]
        description = weather["description"].capitalize()
        time_str    = slot["dt_txt"]

        # ⚠️ Condition 1: Temperature above 35°C
        if temp > 35:
            alerts.append({
                "type":        "🌡️ High Temperature",
                "time":        time_str,
                "temp":        temp,
                "feels_like":  feels_like,
                "humidity":    humidity,
                "description": description,
                "reason":      f"Temperature is {temp:.1f}°C (feels like {feels_like:.1f}°C)"
            })

        # ⚠️ Condition 2: Rain predicted
        rain_keywords = ["rain", "drizzle", "thunderstorm", "shower"]
        if any(word in description.lower() for word in rain_keywords):
            alerts.append({
                "type":        "🌧️ Rain Predicted",
                "time":        time_str,
                "temp":        temp,
                "feels_like":  feels_like,
                "humidity":    humidity,
                "description": description,
                "reason":      f"Condition: {description}"
            })

    print(f"⚠️  Found {len(alerts)} alert(s)")
    return alerts


# ─── GET CURRENT WEATHER SUMMARY ─────────────────────────────────────────────

def get_current(data):
    current     = data["list"][0]
    temp        = current["main"]["temp"]
    feels_like  = current["main"]["feels_like"]
    humidity    = current["main"]["humidity"]
    description = current["weather"][0]["description"].capitalize()
    wind        = current["wind"]["speed"]
    return {
        "temp":        temp,
        "feels_like":  feels_like,
        "humidity":    humidity,
        "description": description,
        "wind":        wind
    }


# ─── BUILD EMAIL HTML ────────────────────────────────────────────────────────

def build_email(alerts, current):
    date_str   = datetime.now().strftime("%A, %d %B %Y")
    alert_rows = ""

    for a in alerts:
        alert_rows += f"""
        <tr>
          <td style="padding:14px;background:#fff8f8;border-left:4px solid #e74c3c;
                     border-radius:4px;margin-bottom:10px;display:block;">
            <strong style="color:#e74c3c;font-size:15px;">{a['type']}</strong><br>
            <span style="color:#555;font-size:13px;">🕐 {a['time']}</span><br>
            <span style="color:#333;font-size:14px;margin-top:6px;display:block;">
              {a['reason']}
            </span>
            <span style="color:#777;font-size:12px;">
              💧 Humidity: {a['humidity']}% &nbsp;|&nbsp;
              🌡️ Feels like: {a['feels_like']:.1f}°C
            </span>
          </td>
        </tr>
        <tr><td style="height:8px;"></td></tr>"""

    html = f"""
<!DOCTYPE html>
<html>
<head><meta charset="UTF-8"></head>
<body style="margin:0;padding:0;background:#f0f4f8;font-family:'Segoe UI',Arial,sans-serif;">

  <table width="100%" cellpadding="0" cellspacing="0" style="padding:30px 0;">
    <tr><td align="center">
      <table width="580" cellpadding="0" cellspacing="0"
             style="background:#fff;border-radius:12px;overflow:hidden;
                    box-shadow:0 4px 20px rgba(0,0,0,0.08);">

        <!-- HEADER -->
        <tr>
          <td style="background:linear-gradient(135deg,#e74c3c,#c0392b);
                     padding:28px 35px;text-align:center;">
            <h1 style="color:#fff;margin:0;font-size:24px;">⚠️ Weather Alert</h1>
            <p style="color:#f5b7b1;margin:6px 0 0;font-size:13px;">{CITY} &nbsp;|&nbsp; {date_str}</p>
          </td>
        </tr>

        <!-- CURRENT WEATHER -->
        <tr>
          <td style="padding:25px 35px 10px;">
            <h2 style="margin:0 0 15px;font-size:16px;color:#333;">📍 Current Weather in {CITY}</h2>
            <table width="100%" cellpadding="0" cellspacing="0"
                   style="background:#f8f9fa;border-radius:8px;padding:15px;">
              <tr>
                <td style="padding:8px 15px;text-align:center;">
                  <div style="font-size:28px;font-weight:700;color:#e74c3c;">
                    {current['temp']:.1f}°C
                  </div>
                  <div style="color:#777;font-size:13px;">{current['description']}</div>
                </td>
                <td style="padding:8px 15px;font-size:13px;color:#555;">
                  🌡️ Feels like: <strong>{current['feels_like']:.1f}°C</strong><br>
                  💧 Humidity: <strong>{current['humidity']}%</strong><br>
                  💨 Wind: <strong>{current['wind']} m/s</strong>
                </td>
              </tr>
            </table>
          </td>
        </tr>

        <!-- ALERTS -->
        <tr>
          <td style="padding:20px 35px;">
            <h2 style="margin:0 0 15px;font-size:16px;color:#e74c3c;">
              🚨 {len(alerts)} Alert(s) in Next 24 Hours
            </h2>
            <table width="100%" cellpadding="0" cellspacing="0">
              {alert_rows}
            </table>
          </td>
        </tr>

        <!-- FOOTER -->
        <tr>
          <td style="background:#f8f9fa;padding:18px 35px;text-align:center;
                     border-top:1px solid #e9ecef;">
            <p style="margin:0;color:#adb5bd;font-size:12px;">
              🤖 Weather Alert Bot &nbsp;|&nbsp; Powered by OpenWeatherMap
            </p>
          </td>
        </tr>

      </table>
    </td></tr>
  </table>

</body>
</html>"""
    return html


# ─── SEND EMAIL ──────────────────────────────────────────────────────────────

def send_email(html, alert_count):
    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"⚠️ Weather Alert for {CITY} — {alert_count} alert(s) today!"
    msg["From"]    = EMAIL_SENDER
    msg["To"]      = EMAIL_RECIPIENT

    msg.attach(MIMEText(html, "html"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.sendmail(EMAIL_SENDER, EMAIL_RECIPIENT, msg.as_string())

    print("✅ Alert email sent!")


# ─── MAIN ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print(f"🌤️  Checking weather for {CITY}...")

    data = fetch_weather()
    if not data:
        exit(1)

    current = get_current(data)
    print(f"   Temp: {current['temp']}°C | {current['description']}")

    alerts = check_conditions(data)

    if alerts:
        print(f"🚨 Conditions met — sending alert email...")
        html = build_email(alerts, current)
        send_email(html, len(alerts))
    else:
        print("✅ All clear — no alerts needed today. No email sent.")
