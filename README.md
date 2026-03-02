# 🤖 FREE WordPress AI Blog Agent
### Auto-publishes daily SEO-optimized posts with 4 images — 100% Free!

---

## 🛠️ WHAT YOU NEED (All Free)

| Tool | Cost | Purpose |
|------|------|---------|
| Ollama | FREE | Local AI that writes your posts |
| Unsplash API | FREE | Blog images (50 req/hr) |
| Pexels API | FREE | Backup images (unlimited) |
| WordPress REST API | FREE | Built into WordPress |
| GitHub Actions | FREE | Runs the script daily |

---

## 📋 STEP-BY-STEP SETUP

### STEP 1 — Install Ollama (Your Free Local AI)
1. Go to https://ollama.com and download for your OS
2. Open terminal and run:
   ```
   ollama pull llama3
   ```
3. Test it works:
   ```
   ollama run llama3 "Say hello"
   ```

---

### STEP 2 — Get Free Unsplash API Key
1. Go to https://unsplash.com/developers
2. Click "Register as a developer"
3. Create a new app
4. Copy your **Access Key**

---

### STEP 3 — Get Free Pexels API Key
1. Go to https://www.pexels.com/api/
2. Click "Get Started"
3. Create a free account
4. Copy your API Key

---

### STEP 4 — Create WordPress Application Password
1. Log in to your WordPress admin
2. Go to **Users > Your Profile**
3. Scroll down to **Application Passwords**
4. Type a name (e.g. "AI Agent") and click **Add New**
5. Copy the generated password (shown only once!)

---

### STEP 5 — Configure the Script
Open `wordpress_ai_agent.py` and fill in the CONFIG section:

```python
CONFIG = {
    "wp_url":         "https://YOUR-SITE.com",      # ← Your WordPress URL
    "wp_username":    "admin",                       # ← Your WP username
    "wp_app_password":"xxxx xxxx xxxx xxxx xxxx",    # ← App password from Step 4
    "unsplash_key":   "your_unsplash_key",           # ← From Step 2
    "pexels_key":     "your_pexels_key",             # ← From Step 3
    "blog_niche":     "technology and AI",           # ← YOUR blog topic
    "post_status":    "draft",                       # ← Use "draft" to review first!
}
```

> 💡 TIP: Set `post_status` to `"draft"` first so you can review posts before they go live!

---

### STEP 6 — Install Python Dependencies
```bash
pip install -r requirements.txt
```

---

### STEP 7 — Test Run (Local)
```bash
python wordpress_ai_agent.py --once
```

If successful, you'll see your post in WordPress!

---

### STEP 8 — Set Up GitHub Actions (Auto Daily Posts)

1. Create a free GitHub account at https://github.com
2. Create a new **private** repository
3. Upload all files to the repo
4. Go to **Settings > Secrets and variables > Actions**
5. Add these secrets one by one:

   | Secret Name | Value |
   |-------------|-------|
   | `WP_URL` | https://your-site.com |
   | `WP_USERNAME` | your WordPress username |
   | `WP_APP_PASSWORD` | your app password |
   | `UNSPLASH_KEY` | your Unsplash key |
   | `PEXELS_KEY` | your Pexels key |

6. Go to **Actions** tab in your repo
7. Click **"Daily WordPress AI Blog Post"**
8. Click **"Run workflow"** to test it!

✅ After that, it will run automatically every day at 8:00 AM UTC.

---

## ⚙️ CUSTOMIZE IT

### Change posting time
In `.github/workflows/daily_post.yml`:
```yaml
- cron: '0 8 * * *'   # Change 8 to your preferred hour (UTC)
```

### Change AI model
In `wordpress_ai_agent.py` CONFIG:
```python
"ollama_model": "mistral",   # Options: llama3, mistral, gemma2, phi3
```

### Change your blog niche
```python
"blog_niche": "health and wellness",   # Write whatever your blog is about
```

### Number of images per post
```python
"images_per_post": 5,   # Up to 5 images per post
```

---

## 🔧 TROUBLESHOOTING

**Ollama not working?**
- Make sure it's running: `ollama serve`
- Check the model is downloaded: `ollama list`

**WordPress returning 401 error?**
- Double-check your username and app password
- Make sure REST API is not blocked by a security plugin

**No images appearing?**
- Verify your Unsplash/Pexels API keys are correct
- Check your daily API limits haven't been hit

**GitHub Actions failing?**
- Check all 5 secrets are added correctly
- View the Actions log for error details

---

## 📞 SEO PLUGINS (Recommended — Free)

Install one of these free WordPress plugins to maximize SEO:
- **Yoast SEO** (free version) — The script fills in Yoast fields automatically
- **Rank Math** (free version) — Also auto-filled by the script

---

*Built with ❤️ using Ollama + Unsplash + Pexels + WordPress REST API*
