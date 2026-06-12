# 📰 Morning News Digest Bot

Scrapes **BBC News**, **The Hindu**, and **Times of India** every morning at **7:00 AM IST**,
compiles top headlines into a beautiful HTML email, and sends it automatically via GitHub Actions.

---

## 📁 Project Structure

```
your-repo/
├── news_scraper.py               ← Main script
├── requirements.txt              ← Python dependencies
├── .gitignore
├── README.md
└── .github/
    └── workflows/
        └── news_digest.yml       ← GitHub Actions scheduler
```

---

## 🚀 Setup Instructions (Step by Step)

### Step 1 — Create a GitHub Repository

1. Go to [github.com](https://github.com) → click **"New repository"**
2. Name it something like `morning-news-bot`
3. Set it to **Public** or **Private** (both work)
4. Click **Create repository**

---

### Step 2 — Upload the Files

Upload these files exactly as shown in the folder structure above:
- `news_scraper.py`
- `requirements.txt`
- `.gitignore`
- `.github/workflows/news_digest.yml`  ← this folder path matters!

**Via GitHub website:**
1. Click **"Add file" → "Upload files"** for the root files
2. For the workflow file, you need to create folders:
   - Click **"Add file" → "Create new file"**
   - Type the path: `.github/workflows/news_digest.yml`
   - Paste the content of the yml file

---

### Step 3 — Create a Gmail App Password

> Gmail requires an **App Password** (not your regular password) for scripts.

1. Go to your Google Account → [myaccount.google.com](https://myaccount.google.com)
2. Click **Security** → enable **2-Step Verification** (if not already on)
3. Search for **"App passwords"** in the search bar
4. Select **"Mail"** as the app → click **Generate**
5. Copy the **16-character password** shown (e.g., `abcd efgh ijkl mnop`)

---

### Step 4 — Add GitHub Secrets

Your email credentials must be stored as **GitHub Secrets** (never in code).

1. In your GitHub repo → click **Settings**
2. Left sidebar → **Secrets and variables → Actions**
3. Click **"New repository secret"** and add these 3 secrets:

| Secret Name        | Value                              |
|--------------------|------------------------------------|
| `EMAIL_SENDER`     | your Gmail address (e.g., you@gmail.com) |
| `EMAIL_PASSWORD`   | the 16-char App Password from Step 3 |
| `EMAIL_RECIPIENT`  | email where you want to receive the digest |

---

### Step 5 — Enable GitHub Actions

1. In your repo → click the **"Actions"** tab
2. If prompted, click **"I understand my workflows, go ahead and enable them"**

---

### Step 6 — Test It Manually

Don't wait until 7 AM — run it right now!

1. Go to **Actions** tab in your repo
2. Click **"Morning News Digest"** on the left
3. Click **"Run workflow"** → **"Run workflow"** (green button)
4. Watch the logs — you should see `✅ Email sent successfully!`
5. Check your inbox! 📬

---

## ⏰ Schedule

The bot runs at **7:00 AM IST** (1:30 AM UTC) every day.

To change the time, edit this line in `news_digest.yml`:
```yaml
- cron: "30 1 * * *"
#         ↑  ↑
#         min hour (UTC)
```

**IST to UTC = subtract 5 hours 30 minutes**

---

## 🛠 Troubleshooting

| Problem | Fix |
|---------|-----|
| Email not received | Check spam folder; verify App Password in secrets |
| 0 headlines scraped | Website may have changed structure; re-run to check |
| Workflow not triggering | Make sure Actions tab is enabled in your repo |
| Authentication error | Re-generate Gmail App Password and update the secret |

---

## 📬 Sample Email Preview

The email includes:
- 🌍 **BBC News** — 5 top international headlines
- 🪷 **The Hindu** — 5 top India/world headlines  
- 🇮🇳 **Times of India** — 5 top headlines
- Each headline has a **source link** to the full article
- Beautiful gradient header with today's date
