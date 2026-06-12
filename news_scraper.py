import requests
from bs4 import BeautifulSoup
from datetime import datetime
import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

# ─── SCRAPER FUNCTIONS ───────────────────────────────────────────────────────

def scrape_bbc():
    headlines = []
    try:
        url = "https://www.bbc.com/news"
        headers = {"User-Agent": "Mozilla/5.0"}
        res = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        seen = set()
        for tag in soup.find_all("h3"):
            a = tag.find("a", href=True)
            if not a:
                a = tag.find_parent("a", href=True)
            if a:
                title = tag.get_text(strip=True)
                link = a["href"]
                if not link.startswith("http"):
                    link = "https://www.bbc.com" + link
                if title and title not in seen and len(title) > 15:
                    seen.add(title)
                    headlines.append({"title": title, "link": link, "time": "Today"})
            if len(headlines) >= 5:
                break
    except Exception as e:
        print(f"BBC error: {e}")
    return headlines


def scrape_thehindu():
    headlines = []
    try:
        url = "https://www.thehindu.com/"
        headers = {"User-Agent": "Mozilla/5.0"}
        res = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        seen = set()
        for tag in soup.find_all("h3", class_=lambda c: c and "title" in c.lower()):
            a = tag.find("a", href=True)
            if a:
                title = a.get_text(strip=True)
                link = a["href"]
                if not link.startswith("http"):
                    link = "https://www.thehindu.com" + link
                if title and title not in seen and len(title) > 15:
                    seen.add(title)
                    headlines.append({"title": title, "link": link, "time": "Today"})
            if len(headlines) >= 5:
                break

        # fallback: any h3 with anchor
        if not headlines:
            for tag in soup.find_all("h3"):
                a = tag.find("a", href=True)
                if a:
                    title = a.get_text(strip=True)
                    link = a["href"]
                    if not link.startswith("http"):
                        link = "https://www.thehindu.com" + link
                    if title and title not in seen and len(title) > 15:
                        seen.add(title)
                        headlines.append({"title": title, "link": link, "time": "Today"})
                if len(headlines) >= 5:
                    break
    except Exception as e:
        print(f"The Hindu error: {e}")
    return headlines


def scrape_toi():
    headlines = []
    try:
        url = "https://timesofindia.indiatimes.com/"
        headers = {"User-Agent": "Mozilla/5.0"}
        res = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        seen = set()
        for tag in soup.find_all(["h2", "h3"]):
            a = tag.find("a", href=True)
            if a:
                title = a.get_text(strip=True)
                link = a["href"]
                if not link.startswith("http"):
                    link = "https://timesofindia.indiatimes.com" + link
                if title and title not in seen and len(title) > 15:
                    seen.add(title)
                    headlines.append({"title": title, "link": link, "time": "Today"})
            if len(headlines) >= 5:
                break
    except Exception as e:
        print(f"TOI error: {e}")
    return headlines


# ─── EMAIL HTML BUILDER ──────────────────────────────────────────────────────

def build_html(bbc, hindu, toi):
    date_str = datetime.now().strftime("%A, %d %B %Y")

    def render_section(source_name, color, articles):
        if not articles:
            return f"<p style='color:#999;'>Could not fetch headlines from {source_name}.</p>"
        rows = ""
        for i, a in enumerate(articles, 1):
            rows += f"""
            <tr>
              <td style="padding:10px 0; border-bottom:1px solid #f0f0f0;">
                <span style="color:{color};font-weight:600;font-size:13px;">#{i}</span>
                <a href="{a['link']}" style="display:block;color:#1a1a1a;text-decoration:none;
                   font-size:15px;font-weight:500;margin:4px 0 2px 0;line-height:1.4;">
                  {a['title']}
                </a>
                <span style="font-size:12px;color:#888;">🕐 {a['time']} &nbsp;|&nbsp;
                  <a href="{a['link']}" style="color:{color};text-decoration:none;">Read more →</a>
                </span>
              </td>
            </tr>"""
        return f"<table width='100%' cellpadding='0' cellspacing='0'>{rows}</table>"

    html = f"""
<!DOCTYPE html>
<html>
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0"></head>
<body style="margin:0;padding:0;background:#f4f6f9;font-family:'Segoe UI',Arial,sans-serif;">

  <table width="100%" cellpadding="0" cellspacing="0" style="background:#f4f6f9;padding:30px 0;">
    <tr><td align="center">
      <table width="620" cellpadding="0" cellspacing="0" style="background:#ffffff;border-radius:12px;
             overflow:hidden;box-shadow:0 4px 20px rgba(0,0,0,0.08);">

        <!-- HEADER -->
        <tr>
          <td style="background:linear-gradient(135deg,#1a237e,#283593);padding:30px 35px;text-align:center;">
            <h1 style="color:#fff;margin:0;font-size:26px;font-weight:700;letter-spacing:1px;">
              📰 Morning News Digest
            </h1>
            <p style="color:#9fa8da;margin:8px 0 0;font-size:14px;">{date_str}</p>
          </td>
        </tr>

        <!-- INTRO -->
        <tr>
          <td style="padding:20px 35px 10px;background:#e8eaf6;">
            <p style="margin:0;color:#3949ab;font-size:14px;text-align:center;">
              ☕ Good Morning! Here are today's top headlines from 3 sources.
            </p>
          </td>
        </tr>

        <!-- BBC NEWS -->
        <tr>
          <td style="padding:25px 35px 10px;">
            <div style="display:flex;align-items:center;margin-bottom:15px;">
              <div style="width:4px;height:24px;background:#bb1919;border-radius:2px;
                          display:inline-block;margin-right:12px;"></div>
              <h2 style="margin:0;font-size:18px;color:#bb1919;display:inline;">🌍 BBC News</h2>
            </div>
            {render_section("BBC News", "#bb1919", bbc)}
          </td>
        </tr>

        <!-- THE HINDU -->
        <tr>
          <td style="padding:25px 35px 10px;">
            <div style="margin-bottom:15px;">
              <div style="width:4px;height:24px;background:#1a6b3a;border-radius:2px;
                          display:inline-block;margin-right:12px;vertical-align:middle;"></div>
              <h2 style="margin:0;font-size:18px;color:#1a6b3a;display:inline;">🪷 The Hindu</h2>
            </div>
            {render_section("The Hindu", "#1a6b3a", hindu)}
          </td>
        </tr>

        <!-- TIMES OF INDIA -->
        <tr>
          <td style="padding:25px 35px 10px;">
            <div style="margin-bottom:15px;">
              <div style="width:4px;height:24px;background:#d97706;border-radius:2px;
                          display:inline-block;margin-right:12px;vertical-align:middle;"></div>
              <h2 style="margin:0;font-size:18px;color:#d97706;display:inline;">🇮🇳 Times of India</h2>
            </div>
            {render_section("Times of India", "#d97706", toi)}
          </td>
        </tr>

        <!-- FOOTER -->
        <tr>
          <td style="background:#f8f9fa;padding:20px 35px;text-align:center;
                     border-top:1px solid #e9ecef;">
            <p style="margin:0;color:#adb5bd;font-size:12px;">
              Auto-generated by your News Digest Bot 🤖 &nbsp;|&nbsp;
              Delivered every morning at 7:00 AM IST
            </p>
          </td>
        </tr>

      </table>
    </td></tr>
  </table>

</body>
</html>
"""
    return html


# ─── SEND EMAIL ──────────────────────────────────────────────────────────────

def send_email(html_content):
    sender     = os.environ["EMAIL_SENDER"]
    password   = os.environ["EMAIL_PASSWORD"]
    recipient  = os.environ["EMAIL_RECIPIENT"]

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"📰 Morning News Digest — {datetime.now().strftime('%d %b %Y')}"
    msg["From"]    = sender
    msg["To"]      = recipient

    msg.attach(MIMEText(html_content, "html"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender, password)
        server.sendmail(sender, recipient, msg.as_string())
    print("✅ Email sent successfully!")


# ─── MAIN ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("🔍 Scraping BBC News...")
    bbc = scrape_bbc()
    print(f"   Got {len(bbc)} headlines")

    print("🔍 Scraping The Hindu...")
    hindu = scrape_thehindu()
    print(f"   Got {len(hindu)} headlines")

    print("🔍 Scraping Times of India...")
    toi = scrape_toi()
    print(f"   Got {len(toi)} headlines")

    print("📧 Building & sending email...")
    html = build_html(bbc, hindu, toi)
    send_email(html)
