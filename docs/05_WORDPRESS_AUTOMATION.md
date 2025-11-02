# WordPress Automation + Banana AI Image Generation

## Complete WordPress Publishing Pipeline

---

## 📋 Overview

Complete automation untuk:
1. Generate artikel dengan E-E-A-T signals
2. Generate gambar yang match dengan artikel (Banana AI)
3. Upload artikel + gambar ke WordPress
4. Optimize SEO metadata
5. Schedule publishing

---

## 🎨 Part 1: Image Prompting Engineering

### Core Principle
**Prompt harus extract context langsung dari artikel:**
- Keyword utama
- Main topic
- Article tone/style
- Key concepts
- Visual elements yang relevant

### Prompt Structure yang Ketat

```python
class BananaImagePromptGenerator:
    """
    Generate precise prompts untuk Banana AI
    berdasarkan artikel content
    """

    def generate_prompt(self, article_data):
        """
        Extract dari article → Create optimized prompt

        Returns prompt string yang specific untuk Banana
        """

        # 1. Extract article metadata
        keyword = article_data['keyword']
        title = article_data['title']
        excerpt = article_data['excerpt']  # First 2-3 paragraphs
        intent = article_data['intent']  # commercial/informational/etc
        tone = article_data['tone']  # professional/casual/technical

        # 2. Parse article untuk visual concepts
        key_concepts = self.extract_key_concepts(excerpt)
        entities = self.extract_entities(excerpt)

        # 3. Build structured prompt
        prompt = self._build_prompt(
            keyword=keyword,
            title=title,
            concepts=key_concepts,
            entities=entities,
            intent=intent,
            tone=tone
        )

        return prompt

    def _build_prompt(self, keyword, title, concepts, entities, intent, tone):
        """
        Build prompt dengan structure yang ketat

        Format:
        [SUBJECT] + [STYLE] + [MOOD] + [TECHNICAL_SPECS]
        """

        # Subject (dari keyword + title)
        subject = f"{keyword}: {title}"

        # Key concepts untuk visual (extracted dari artikel)
        visual_elements = ", ".join(concepts[:3])  # Top 3 concepts

        # Style berdasarkan intent
        style = self._get_style(intent, tone)

        # Mood/atmosphere
        mood = self._get_mood(intent)

        # Technical specs untuk Banana
        specs = self._get_specs()

        # Build final prompt
        prompt = f"""
Create a professional {style} image for article about "{subject}"

Visual Elements to Include:
- {visual_elements}
{self._format_entities(entities)}

Mood & Atmosphere: {mood}

Style Requirements:
- High quality, professional photography
- Modern and clean aesthetic
- Suitable for blog featured image
- {self._get_composition_guidance(intent)}

Technical Specifications:
{specs}

Constraints:
- No text/watermarks on image
- No people (unless context requires)
- Professional color palette
- Avoid stock photo appearance
- Original and unique composition
"""

        return prompt.strip()

    def extract_key_concepts(self, text):
        """
        Extract top concepts dari excerpt
        Gunakan noun phrases + domain-specific terms

        Example:
        "Machine learning dalam healthcare"
        → ["machine learning", "healthcare", "data analysis"]
        """
        # Simple NLP untuk extract key terms
        # Bisa gunakan NLTK atau keyword extraction
        pass

    def extract_entities(self, text):
        """
        Extract entities (Person, Place, Thing, Concept)

        Example:
        "Apple company menginnovasi technology"
        → ["Apple", "technology", "innovation"]
        """
        # Use NER (Named Entity Recognition)
        pass

    def _get_style(self, intent, tone):
        """
        Determine visual style based on article intent & tone
        """
        style_map = {
            ('commercial', 'professional'): "minimalist product showcase",
            ('commercial', 'casual'): "lifestyle photography",
            ('informational', 'technical'): "technical diagram style",
            ('informational', 'casual'): "infographic style",
            ('transactional', 'professional'): "service/benefit focused",
            ('navigational', 'casual'): "brand lifestyle"
        }
        return style_map.get((intent, tone), "professional photography")

    def _get_mood(self, intent):
        """
        Set mood/atmosphere for image
        """
        mood_map = {
            'commercial': "Professional, trustworthy, premium",
            'informational': "Educational, clear, insightful",
            'transactional': "Action-oriented, exciting, motivating",
            'navigational': "Brand-aligned, inviting"
        }
        return mood_map.get(intent, "Professional and engaging")

    def _get_composition_guidance(self, intent):
        """
        Guide composition based on intent
        """
        guidance_map = {
            'commercial': "Rule of thirds, product-focused, clear visual hierarchy",
            'informational': "Balanced composition, visual clarity, element separation",
            'transactional': "Dynamic composition, movement implied, focal point clear",
            'navigational': "Centered or balanced, brand colors prominent"
        }
        return guidance_map.get(intent, "Balanced and professional")

    def _get_specs(self):
        """
        Technical specifications untuk Banana AI
        """
        return """- Aspect ratio: 16:9 (1200x675px)
- Resolution: High quality (300+ DPI equivalent)
- Color mode: RGB
- No blur or low quality
- Sharp focus throughout"""

    def _format_entities(self, entities):
        """
        Format entities sebagai bullet points
        """
        if not entities:
            return ""
        return "\nKey Entities to Represent:\n" + "\n".join(
            [f"- {entity}" for entity in entities[:5]]
        )

```

### Example: Prompt Output

**Untuk artikel tentang "Machine Learning dalam Healthcare":**

```
Create a professional technical diagram style image for article about "machine learning in healthcare: advanced diagnostics"

Visual Elements to Include:
- Machine learning algorithms
- Medical data analysis
- Healthcare technology
- AI-powered diagnostics
- Digital innovation

Key Entities to Represent:
- Medical professionals
- Patient data
- Neural networks
- Healthcare systems
- Technology integration

Mood & Atmosphere: Educational, clear, insightful

Style Requirements:
- High quality, professional photography
- Modern and clean aesthetic
- Suitable for blog featured image
- Balanced composition, visual clarity, element separation

Technical Specifications:
- Aspect ratio: 16:9 (1200x675px)
- Resolution: High quality (300+ DPI equivalent)
- Color mode: RGB
- No blur or low quality
- Sharp focus throughout

Constraints:
- No text/watermarks on image
- No people (unless context requires)
- Professional color palette
- Avoid stock photo appearance
- Original and unique composition
```

---

## 🎯 Part 2: Banana AI Integration

### Setup

```python
import requests
import asyncio
import aiohttp
from typing import Optional

class BananaAIImageGenerator:
    """
    Integration dengan Banana API untuk image generation
    """

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.banana.dev/v1"
        self.model = "stable-diffusion-xl"  # atau model lain

    async def generate_image(self, prompt: str, style: str = "balanced") -> dict:
        """
        Generate image menggunakan Banana AI

        Args:
            prompt: Detailed prompt untuk image generation
            style: Image generation style (balanced/detailed/simple)

        Returns:
            {
                "image_url": "...",
                "image_base64": "...",
                "metadata": {...}
            }
        """

        payload = {
            "model_name": self.model,
            "prompt": prompt,
            "negative_prompt": "blurry, low quality, watermark, text, logo",
            "num_inference_steps": 50,  # Quality vs speed tradeoff
            "guidance_scale": 7.5,  # How strictly to follow prompt
            "height": 675,
            "width": 1200,
            "num_images": 1,
            "safety_checker": True
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.base_url}/generate",
                json=payload,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=300)
            ) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    return {
                        "success": True,
                        "image_url": result.get("image_url"),
                        "image_base64": result.get("image_base64"),
                        "metadata": {
                            "model": self.model,
                            "prompt_used": prompt,
                            "generated_at": result.get("created_at")
                        }
                    }
                else:
                    error_text = await resp.text()
                    return {
                        "success": False,
                        "error": error_text,
                        "status": resp.status
                    }

```

### Optimization Parameters untuk Banana

```python
class BananaOptimization:
    """
    Parameter optimization untuk hasil terbaik
    """

    # Speed vs Quality
    PRESETS = {
        "fast": {
            "num_inference_steps": 20,  # Lebih cepat, agak kurang detail
            "guidance_scale": 7.0
        },
        "balanced": {
            "num_inference_steps": 50,  # Good balance
            "guidance_scale": 7.5
        },
        "quality": {
            "num_inference_steps": 75,  # Lebih detail, lebih lambat
            "guidance_scale": 8.0
        }
    }

    @staticmethod
    def get_preset(speed: str = "balanced"):
        """Get optimization settings"""
        return BananaOptimization.PRESETS.get(speed, BananaOptimization.PRESETS["balanced"])

```

---

## 🔧 Part 3: WordPress Integration

### WordPress REST API Setup

```python
import base64
from typing import Optional

class WordPressMediaUploader:
    """
    Upload generated images ke WordPress media library
    """

    def __init__(self, site_url: str, username: str, app_password: str):
        """
        Args:
            site_url: WordPress site URL (e.g., https://myblog.com)
            username: WordPress username
            app_password: WordPress application password (bukan regular password!)
        """
        self.site_url = site_url.rstrip('/')
        self.username = username
        self.app_password = app_password
        self.api_endpoint = f"{self.site_url}/wp-json/wp/v2/media"

        # Create auth header
        credentials = f"{username}:{app_password}"
        self.auth_header = base64.b64encode(
            credentials.encode()
        ).decode()

    async def upload_image(
        self,
        image_base64: str,
        filename: str,
        alt_text: str,
        caption: str = "",
        description: str = ""
    ) -> dict:
        """
        Upload image ke WordPress

        Args:
            image_base64: Image dalam base64 format
            filename: Nama file (e.g., "article-001.jpg")
            alt_text: Alt text untuk SEO (HARUS INCLUDE KEYWORD)
            caption: Image caption
            description: Image description

        Returns:
            {
                "success": True/False,
                "media_id": 12345,
                "image_url": "https://...",
                "error": "..." (if failed)
            }
        """

        # Convert base64 to bytes
        image_bytes = base64.b64decode(image_base64)

        headers = {
            "Authorization": f"Basic {self.auth_header}",
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Content-Type": "image/jpeg"
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(
                self.api_endpoint,
                data=image_bytes,
                headers=headers
            ) as resp:
                if resp.status in [200, 201]:
                    result = await resp.json()

                    # Update media metadata
                    media_id = result.get('id')
                    await self._update_media_meta(
                        media_id,
                        alt_text=alt_text,
                        caption=caption,
                        description=description
                    )

                    return {
                        "success": True,
                        "media_id": media_id,
                        "image_url": result.get('source_url'),
                        "media_details": result.get('media_details')
                    }
                else:
                    error_text = await resp.text()
                    return {
                        "success": False,
                        "error": error_text,
                        "status": resp.status
                    }

    async def _update_media_meta(
        self,
        media_id: int,
        alt_text: str,
        caption: str = "",
        description: str = ""
    ):
        """
        Update media metadata (alt text, caption, etc)
        """

        update_endpoint = f"{self.api_endpoint}/{media_id}"

        payload = {
            "alt_text": alt_text,
            "caption": caption,
            "description": description
        }

        headers = {
            "Authorization": f"Basic {self.auth_header}",
            "Content-Type": "application/json"
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(
                update_endpoint,
                json=payload,
                headers=headers
            ) as resp:
                return resp.status in [200, 201]

```

---

## 📝 Part 4: Article Publishing

### Complete Publishing Workflow

```python
class WordPressPublisher:
    """
    Publish artikel + gambar ke WordPress
    """

    def __init__(self, site_url: str, username: str, app_password: str):
        self.site_url = site_url.rstrip('/')
        self.posts_endpoint = f"{self.site_url}/wp-json/wp/v2/posts"
        self.media_uploader = WordPressMediaUploader(
            site_url, username, app_password
        )

        credentials = f"{username}:{app_password}"
        self.auth_header = base64.b64encode(
            credentials.encode()
        ).decode()

    async def publish_article(
        self,
        article_data: dict,
        image_base64: str,
        image_filename: str,
        publish: bool = True
    ) -> dict:
        """
        Complete publication pipeline

        Args:
            article_data: {
                "title": "...",
                "content": "...",
                "excerpt": "...",
                "keyword": "...",
                "meta_description": "...",
                "category": 0,  # Category ID
                "tags": [1, 2, 3],  # Tag IDs
                "seo_data": {...}  # Yoast/Rank Math format
            }
            image_base64: Featured image base64
            image_filename: Featured image filename
            publish: True untuk publish, False untuk draft

        Returns:
            {
                "success": True/False,
                "post_id": 12345,
                "post_url": "https://...",
                "featured_image_id": 99,
                "errors": []
            }
        """

        errors = []

        # Step 1: Upload featured image
        print("📸 Uploading featured image...")
        image_upload = await self.media_uploader.upload_image(
            image_base64=image_base64,
            filename=image_filename,
            alt_text=article_data.get("keyword", "Featured image"),
            caption=article_data.get("title", ""),
            description=article_data.get("excerpt", "")
        )

        if not image_upload["success"]:
            errors.append(f"Image upload failed: {image_upload.get('error')}")
            media_id = None
        else:
            media_id = image_upload["media_id"]
            print(f"✅ Image uploaded (ID: {media_id})")

        # Step 2: Prepare article content
        print("📝 Preparing article content...")
        post_data = {
            "title": article_data.get("title", ""),
            "content": article_data.get("content", ""),
            "excerpt": article_data.get("excerpt", ""),
            "status": "publish" if publish else "draft",
            "comment_status": "open",
            "ping_status": "open"
        }

        # Add featured image if uploaded
        if media_id:
            post_data["featured_media"] = media_id

        # Add categories & tags
        if article_data.get("category"):
            post_data["categories"] = [article_data["category"]]

        if article_data.get("tags"):
            post_data["tags"] = article_data["tags"]

        # Add SEO meta (for Yoast/Rank Math plugins)
        if article_data.get("seo_data"):
            post_data["yoast_head_json"] = article_data["seo_data"]

        # Step 3: Create post
        print("🚀 Creating post...")
        headers = {
            "Authorization": f"Basic {self.auth_header}",
            "Content-Type": "application/json"
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(
                self.posts_endpoint,
                json=post_data,
                headers=headers
            ) as resp:
                if resp.status in [200, 201]:
                    result = await resp.json()
                    post_id = result.get('id')
                    post_url = result.get('link')

                    print(f"✅ Post published! ID: {post_id}")

                    return {
                        "success": True,
                        "post_id": post_id,
                        "post_url": post_url,
                        "featured_image_id": media_id,
                        "errors": errors if errors else []
                    }
                else:
                    error_text = await resp.text()
                    errors.append(f"Post creation failed: {error_text}")

                    return {
                        "success": False,
                        "post_id": None,
                        "post_url": None,
                        "featured_image_id": media_id,
                        "errors": errors
                    }

```

---

## 🔄 Part 5: Complete Pipeline

```python
async def run_wordpress_publishing_pipeline(
    article_data: dict,
    banana_api_key: str,
    wordpress_config: dict
):
    """
    Complete end-to-end pipeline:
    1. Generate image dengan Banana AI (dari article context)
    2. Upload gambar ke WordPress
    3. Publish artikel dengan featured image
    """

    # Initialize
    image_generator = BananaAIImageGenerator(banana_api_key)
    prompt_generator = BananaImagePromptGenerator()
    publisher = WordPressPublisher(
        site_url=wordpress_config['site_url'],
        username=wordpress_config['username'],
        app_password=wordpress_config['app_password']
    )

    # Step 1: Generate optimized prompt dari article
    print(f"📝 Generating image prompt for '{article_data['title']}'...")
    image_prompt = prompt_generator.generate_prompt(article_data)
    print(f"Generated prompt:\n{image_prompt}\n")

    # Step 2: Generate image dengan Banana AI
    print("🎨 Generating image with Banana AI...")
    image_result = await image_generator.generate_image(
        prompt=image_prompt,
        style="balanced"
    )

    if not image_result['success']:
        print(f"❌ Image generation failed: {image_result['error']}")
        return {
            "success": False,
            "error": "Image generation failed"
        }

    print(f"✅ Image generated!")

    # Step 3: Publish article + image to WordPress
    print("📤 Publishing to WordPress...")
    publish_result = await publisher.publish_article(
        article_data=article_data,
        image_base64=image_result['image_base64'],
        image_filename=f"{article_data['keyword'].replace(' ', '-')}-featured.jpg",
        publish=True
    )

    if publish_result['success']:
        print(f"✅ Article published!")
        print(f"   URL: {publish_result['post_url']}")
        print(f"   Post ID: {publish_result['post_id']}")
    else:
        print(f"❌ Publishing failed: {publish_result['errors']}")

    return publish_result

```

### Usage Example

```python
# Configuration
article_data = {
    "keyword": "machine learning in healthcare",
    "title": "Machine Learning in Healthcare: Advanced Diagnostics and Treatment",
    "excerpt": "Explore how machine learning is revolutionizing healthcare...",
    "content": "<h2>Introduction</h2>...",  # Full HTML content
    "intent": "informational",
    "tone": "professional",
    "meta_description": "Discover how ML transforms healthcare with better diagnostics...",
    "category": 5,  # WordPress category ID
    "tags": [10, 15, 20],  # WordPress tag IDs
    "seo_data": {...}  # Optional SEO metadata
}

wordpress_config = {
    "site_url": "https://yourblog.com",
    "username": "admin",
    "app_password": "xxxx xxxx xxxx xxxx"  # From WordPress
}

# Run pipeline
result = await run_wordpress_publishing_pipeline(
    article_data=article_data,
    banana_api_key="your_banana_api_key",
    wordpress_config=wordpress_config
)

# Result:
# {
#     "success": True,
#     "post_id": 12345,
#     "post_url": "https://yourblog.com/machine-learning-healthcare/",
#     "featured_image_id": 999,
#     "errors": []
# }
```

---

## ⚙️ Configuration (.env)

```env
# Banana AI
BANANA_API_KEY=your_banana_key

# WordPress
WORDPRESS_SITE_URL=https://yourblog.com
WORDPRESS_USERNAME=admin
WORDPRESS_APP_PASSWORD=xxxx xxxx xxxx xxxx

# Image Generation Settings
IMAGE_QUALITY=balanced  # fast/balanced/quality
IMAGE_WIDTH=1200
IMAGE_HEIGHT=675
IMAGE_FORMAT=jpg

# Publishing Settings
PUBLISH_IMMEDIATELY=true  # atau false untuk draft
AUTO_CATEGORY=5  # Default category ID
AUTO_TAGS=10,15,20  # Default tag IDs

# Prompting
INCLUDE_KEY_CONCEPTS=true
INCLUDE_ENTITIES=true
PROMPT_STYLE=detailed  # detailed/simple/concise
```

---

## 🎯 Key Points: Prompt Engineering untuk Match Artikel

### Rule #1: Extract Context dari Artikel
```python
# ✅ BAIK - Extract dari article
article_excerpt = "Machine learning algorithms analyze medical images..."
prompt = f"Create image showing {extracted_concepts}"

# ❌ JELEK - Generic prompt
prompt = "Create medical image"
```

### Rule #2: Include Key Concepts
```python
# ✅ BAIK - Specific concepts
concepts = ["machine learning", "medical imaging", "AI diagnostics"]
prompt = f"Image featuring {concepts}"

# ❌ JELEK - Vague
prompt = "Medical image"
```

### Rule #3: Match Article Intent
```python
# ✅ BAIK - Intent-aware
if intent == "commercial":
    prompt += "Professional product showcase style"
elif intent == "informational":
    prompt += "Technical diagram style"

# ❌ JELEK - Ignore intent
prompt = "Any style"
```

### Rule #4: Add Technical Specs
```python
# ✅ BAIK - Clear specs
specs = "1200x675px, high quality, sharp focus, professional"
prompt += specs

# ❌ JELEK - No specs
# Gambar bisa keluar blurry, low quality
```

### Rule #5: Negative Prompt
```python
# ✅ BAIK - Explicit constraints
negative_prompt = "blurry, watermark, text, low quality, stock photo"

# ❌ JELEK - No constraints
# Bisa hasilkan watermark, text, blurry
```

---

## 📊 Success Metrics

Track ini untuk setiap artikel:

```
✅ Prompt generation time: < 2 sec
✅ Image generation time: 30-60 sec
✅ Image relevance to article: 90%+
✅ WordPress upload success: 100%
✅ Featured image display: Correct
✅ SEO metadata saved: 100%
✅ Total time per article: < 3 min
```

---

## 🚨 Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Image tidak match artikel | Prompt terlalu generic | Increase specificity dalam prompt |
| Image quality rendah | Inference steps terlalu sedikit | Use "quality" preset |
| Upload WordPress failed | App password salah | Verify credentials |
| Featured image tidak tampil | Media ID tidak assigned | Check media upload response |
| Prompt too long | Include semua data | Limit to top 3-5 concepts |

---

## Next Steps

1. Get Banana API key: https://app.banana.dev
2. Create WordPress Application Password
3. Configure `.env` dengan credentials
4. Test image generation
5. Test WordPress upload
6. Run full pipeline

---

*Production-Ready WordPress Automation with AI Image Generation*
