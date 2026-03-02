"""
=============================================================
 FREE WordPress AI Blog Agent
 Uses: Ollama (local AI) + Unsplash/Pexels (free images)
       + WordPress REST API + GitHub Actions (free scheduler)
=============================================================
"""

import requests
import json
import base64
import random
import time
import logging
import re
from datetime import datetime

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")
log = logging.getLogger(__name__)

# ─────────────────────────────────────────────
#  ✅ CONFIG — Fill in your details here
# ─────────────────────────────────────────────
CONFIG = {
    # ── WordPress ──────────────────────────────
    "wp_url":         "https://YOUR-SITE.com",        # e.g. https://myblog.com
    "wp_username":    "YOUR_WP_USERNAME",
    "wp_app_password":"YOUR_WP_APP_PASSWORD",          # WP > Users > Application Passwords

    # ── Ollama (100% local & free) ─────────────
    "ollama_url":     "http://localhost:11434",
    "ollama_model":   "llama3",                        # or mistral, gemma2, phi3

    # ── Free Image APIs ────────────────────────
    "unsplash_key":   "YOUR_UNSPLASH_ACCESS_KEY",      # https://unsplash.com/developers
    "pexels_key":     "YOUR_PEXELS_API_KEY",           # https://www.pexels.com/api/

    # ── Blog Settings ──────────────────────────
    "blog_niche":     "technology and AI",             # ← change to YOUR niche
    "post_status":    "publish",                       # "draft" to review first
    "images_per_post": 4,
}


# ═══════════════════════════════════════════════════════════
#  1. AI CONTENT GENERATOR (Ollama)
# ═══════════════════════════════════════════════════════════

def generate_with_ollama(prompt: str) -> str:
    """Send a prompt to local Ollama and return the response."""
    try:
        resp = requests.post(
            f"{CONFIG['ollama_url']}/api/generate",
            json={"model": CONFIG["ollama_model"], "prompt": prompt, "stream": False},
            timeout=120,
        )
        resp.raise_for_status()
        return resp.json().get("response", "").strip()
    except Exception as e:
        log.error(f"Ollama error: {e}")
        raise


def generate_blog_topic() -> dict:
    """Generate a fresh SEO-friendly blog topic."""
    prompt = f"""You are an SEO expert. Generate a blog post idea for the niche: {CONFIG['blog_niche']}.

Return ONLY valid JSON (no markdown, no explanation) in this exact format:
{{
  "title": "Engaging SEO title under 60 characters",
  "focus_keyword": "main keyword phrase",
  "secondary_keywords": ["keyword2", "keyword3", "keyword4"],
  "meta_description": "Compelling meta description under 155 characters",
  "slug": "url-friendly-slug-here",
  "outline": ["Introduction", "Section 1 heading", "Section 2 heading", "Section 3 heading", "Section 4 heading", "Conclusion"]
}}"""

    raw = generate_with_ollama(prompt)
    # Strip any markdown code fences if present
    raw = re.sub(r"```json|```", "", raw).strip()
    return json.loads(raw)


def generate_blog_content(topic: dict) -> str:
    """Generate full SEO-optimized blog post HTML."""
    outline_str = "\n".join(f"- {h}" for h in topic["outline"])
    prompt = f"""You are a professional SEO content writer. Write a detailed, engaging blog post.

Title: {topic['title']}
Focus Keyword: {topic['focus_keyword']}
Secondary Keywords: {', '.join(topic['secondary_keywords'])}
Outline:
{outline_str}

Requirements:
- 1200-1500 words
- Use the focus keyword in the first 100 words
- Use H2 tags for main sections, H3 for subsections
- Include a FAQ section at the end (3-4 questions)
- Natural keyword placement, not stuffed
- Write in HTML format with proper <h2>, <h3>, <p>, <ul>, <strong> tags
- Add a compelling introduction and strong conclusion
- Do NOT include the main <h1> title (WordPress adds it automatically)

Write the full HTML content now:"""

    return generate_with_ollama(prompt)


# ═══════════════════════════════════════════════════════════
#  2. IMAGE FETCHER (Unsplash + Pexels — both free)
# ═══════════════════════════════════════════════════════════

def fetch_unsplash_images(query: str, count: int) -> list:
    """Fetch free images from Unsplash API."""
    try:
        resp = requests.get(
            "https://api.unsplash.com/search/photos",
            params={"query": query, "per_page": count, "orientation": "landscape"},
            headers={"Authorization": f"Client-ID {CONFIG['unsplash_key']}"},
            timeout=15,
        )
        resp.raise_for_status()
        results = resp.json().get("results", [])
        return [
            {
                "url": img["urls"]["regular"],
                "alt": img.get("alt_description") or query,
                "credit": img["user"]["name"],
                "source": "Unsplash",
            }
            for img in results
        ]
    except Exception as e:
        log.warning(f"Unsplash error: {e}")
        return []


def fetch_pexels_images(query: str, count: int) -> list:
    """Fetch free images from Pexels API."""
    try:
        resp = requests.get(
            "https://api.pexels.com/v1/search",
            params={"query": query, "per_page": count, "orientation": "landscape"},
            headers={"Authorization": CONFIG["pexels_key"]},
            timeout=15,
        )
        resp.raise_for_status()
        photos = resp.json().get("photos", [])
        return [
            {
                "url": p["src"]["large"],
                "alt": p.get("alt") or query,
                "credit": p["photographer"],
                "source": "Pexels",
            }
            for p in photos
        ]
    except Exception as e:
        log.warning(f"Pexels error: {e}")
        return []


def get_images(keyword: str, count: int = 4) -> list:
    """Get images from Unsplash first, fallback to Pexels."""
    images = fetch_unsplash_images(keyword, count)
    if len(images) < count:
        needed = count - len(images)
        images += fetch_pexels_images(keyword, needed)
    return images[:count]


# ═══════════════════════════════════════════════════════════
#  3. WORDPRESS PUBLISHER
# ═══════════════════════════════════════════════════════════

def wp_auth_header() -> dict:
    """Build WordPress Basic Auth header."""
    token = base64.b64encode(
        f"{CONFIG['wp_username']}:{CONFIG['wp_app_password']}".encode()
    ).decode()
    return {"Authorization": f"Basic {token}", "Content-Type": "application/json"}


def upload_image_to_wp(image_url: str, alt_text: str, filename: str) -> int | None:
    """Download image and upload it to WordPress Media Library."""
    try:
        img_data = requests.get(image_url, timeout=20).content
        headers = {
            "Authorization": wp_auth_header()["Authorization"],
            "Content-Disposition": f'attachment; filename="{filename}.jpg"',
            "Content-Type": "image/jpeg",
        }
        resp = requests.post(
            f"{CONFIG['wp_url']}/wp-json/wp/v2/media",
            headers=headers,
            data=img_data,
            timeout=30,
        )
        resp.raise_for_status()
        media_id = resp.json()["id"]

        # Set alt text for SEO
        requests.post(
            f"{CONFIG['wp_url']}/wp-json/wp/v2/media/{media_id}",
            headers=wp_auth_header(),
            json={"alt_text": alt_text, "caption": alt_text},
            timeout=15,
        )
        log.info(f"  ✅ Uploaded image {media_id}: {alt_text}")
        return media_id
    except Exception as e:
        log.warning(f"  ⚠️ Image upload failed: {e}")
        return None


def inject_images_into_content(html_content: str, images: list, wp_image_ids: list) -> str:
    """Inject images evenly throughout the blog post content."""
    sections = html_content.split("</h2>")
    if len(sections) <= 1 or not images:
        return html_content

    result = []
    img_index = 0

    for i, section in enumerate(sections):
        result.append(section)
        if i < len(sections) - 1:
            result.append("</h2>")
            # Insert an image after every other H2
            if img_index < len(images):
                img = images[img_index]
                media_id = wp_image_ids[img_index] if img_index < len(wp_image_ids) else None
                if media_id:
                    img_block = f"""
<figure class="wp-block-image size-large">
  <img src="{img['url']}" alt="{img['alt']}" class="wp-image-{media_id}"/>
  <figcaption>Photo by {img['credit']} on {img['source']}</figcaption>
</figure>
"""
                else:
                    img_block = f"""
<figure class="wp-block-image size-large">
  <img src="{img['url']}" alt="{img['alt']}"/>
  <figcaption>Photo by {img['credit']} on {img['source']}</figcaption>
</figure>
"""
                result.append(img_block)
                img_index += 1

    return "".join(result)


def publish_to_wordpress(topic: dict, content: str, featured_image_id: int | None) -> dict:
    """Publish the blog post to WordPress."""
    post_data = {
        "title":   topic["title"],
        "content": content,
        "status":  CONFIG["post_status"],
        "slug":    topic["slug"],
        "meta": {
            # Yoast SEO fields (works if Yoast is installed)
            "_yoast_wpseo_title":           topic["title"],
            "_yoast_wpseo_metadesc":        topic["meta_description"],
            "_yoast_wpseo_focuskw":         topic["focus_keyword"],
            # Rank Math fields (works if Rank Math is installed)
            "rank_math_focus_keyword":      topic["focus_keyword"],
            "rank_math_description":        topic["meta_description"],
        },
    }
    if featured_image_id:
        post_data["featured_media"] = featured_image_id

    resp = requests.post(
        f"{CONFIG['wp_url']}/wp-json/wp/v2/posts",
        headers=wp_auth_header(),
        json=post_data,
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()


# ═══════════════════════════════════════════════════════════
#  4. MAIN AGENT — runs the full pipeline
# ═══════════════════════════════════════════════════════════

def run_agent():
    """Full pipeline: generate topic → write content → fetch images → publish."""
    log.info("═" * 55)
    log.info("🤖 WordPress AI Agent Starting...")
    log.info(f"   Niche: {CONFIG['blog_niche']}")
    log.info(f"   Time:  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    log.info("═" * 55)

    # ── Step 1: Generate topic ─────────────────────────────
    log.info("📝 Step 1: Generating blog topic with Ollama...")
    topic = generate_blog_topic()
    log.info(f"   Title:   {topic['title']}")
    log.info(f"   Keyword: {topic['focus_keyword']}")

    # ── Step 2: Write content ──────────────────────────────
    log.info("✍️  Step 2: Writing full blog post...")
    content = generate_blog_content(topic)
    log.info(f"   Content length: {len(content)} characters")

    # ── Step 3: Fetch images ───────────────────────────────
    log.info(f"🖼️  Step 3: Fetching {CONFIG['images_per_post']} free images...")
    images = get_images(topic["focus_keyword"], CONFIG["images_per_post"])
    log.info(f"   Found {len(images)} images")

    # ── Step 4: Upload images to WordPress ────────────────
    log.info("⬆️  Step 4: Uploading images to WordPress...")
    wp_image_ids = []
    for i, img in enumerate(images):
        fname = f"{topic['slug']}-image-{i+1}"
        media_id = upload_image_to_wp(img["url"], img["alt"], fname)
        if media_id:
            wp_image_ids.append(media_id)
        time.sleep(1)  # be gentle with the API

    featured_id = wp_image_ids[0] if wp_image_ids else None

    # ── Step 5: Inject images into content ────────────────
    log.info("🔗 Step 5: Injecting images into content...")
    content_with_images = inject_images_into_content(content, images, wp_image_ids)

    # ── Step 6: Publish to WordPress ──────────────────────
    log.info("🚀 Step 6: Publishing to WordPress...")
    post = publish_to_wordpress(topic, content_with_images, featured_id)
    post_url = post.get("link", "N/A")

    log.info("═" * 55)
    log.info("✅ SUCCESS! Post published!")
    log.info(f"   🔗 URL:    {post_url}")
    log.info(f"   📌 Title:  {topic['title']}")
    log.info(f"   🖼️  Images: {len(wp_image_ids)} uploaded")
    log.info("═" * 55)

    return post_url


# ═══════════════════════════════════════════════════════════
#  5. ENTRY POINT
# ═══════════════════════════════════════════════════════════

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--once":
        # Run immediately once (used by GitHub Actions)
        run_agent()
    else:
        # Run on a daily schedule (local mode)
        import schedule

        POST_TIME = "08:00"  # Change this to your preferred daily time
        log.info(f"⏰ Scheduler started — posting daily at {POST_TIME}")
        schedule.every().day.at(POST_TIME).do(run_agent)

        # Also run once immediately on start
        run_agent()

        while True:
            schedule.run_pending()
            time.sleep(60)
