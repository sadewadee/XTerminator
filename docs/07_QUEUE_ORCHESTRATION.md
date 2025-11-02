# Queue-Based Orchestration System

## Asynchronous Task Pipeline dengan Redis Queue (RQ)

---

## 📋 Overview

Sistem untuk **decouple modules** agar tidak saling tunggu:

```
Keyword Discovery (SERP-based) → Queue (Keyword Tasks)
    ↓
Deduplication → Queue (SERP Tasks)
    ↓
SERP Scraper → Queue (Content Tasks)
    ↓
Tone Detection → Queue (Generation Tasks)
    ↓
Content Generation → Queue (Image Tasks)
    ↓
Image Generation → Queue (Publishing Tasks)
    ↓
WordPress Publisher (1 per day)
```

**Key Benefits:**
- ✅ Keyword Discovery bisa terus discover keywords tanpa tunggu SERP
- ✅ SERP scraper bisa terus scrape tanpa tunggu generation
- ✅ Content generation bisa parallel
- ✅ Images bisa generated sementara artikel masih di queue
- ✅ WordPress publish exactly 1 per day (scheduled)

---

## 🏗️ Part 1: Architecture Overview

### Queue Structure

```python
class QueueManager:
    """
    Redis Queue structure untuk orchestration
    """

    QUEUES = {
        # Priority queues (high priority = process first)
        "keywords_discovery": {
            "priority": 100,
            "workers": 2,
            "timeout": 600,
            "description": "Discover keywords via SERP signals"
        },

        "deduplication": {
            "priority": 90,
            "workers": 1,
            "timeout": 300,
            "description": "Deduplicate + score keywords"
        },

        "serp_collection": {
            "priority": 80,
            "workers": 3,
            "timeout": 300,
            "description": "Scrape SERP data per keyword"
        },

        "tone_detection": {
            "priority": 70,
            "workers": 2,
            "timeout": 120,
            "description": "Extract tone dari top 3 articles"
        },

        "content_generation": {
            "priority": 60,
            "workers": 2,
            "timeout": 180,
            "description": "Generate article dengan tone constraints"
        },

        "image_generation": {
            "priority": 50,
            "workers": 2,
            "timeout": 120,
            "description": "Generate featured image (Banana AI)"
        },

        "wordpress_publishing": {
            "priority": 40,
            "workers": 1,
            "timeout": 60,
            "description": "Publish artikel ke WordPress"
        }
    }

    def __init__(self, redis_url: str = "redis://localhost:6379"):
        """
        Initialize queue manager dengan Redis connection
        """
        import redis
        from rq import Queue

        self.redis_conn = redis.from_url(redis_url)
        self.queues = {}

        # Initialize semua queues
        for queue_name, config in self.QUEUES.items():
            self.queues[queue_name] = Queue(
                name=queue_name,
                connection=self.redis_conn,
                default_timeout=config['timeout']
            )

    def get_queue(self, queue_name: str):
        """Get queue by name"""
        return self.queues.get(queue_name)

    def enqueue_job(self, queue_name: str, func, *args, **kwargs):
        """
        Enqueue job ke queue

        Returns: Job ID
        """
        queue = self.get_queue(queue_name)
        if not queue:
            raise ValueError(f"Queue {queue_name} not found")

        job = queue.enqueue(
            func,
            *args,
            **kwargs,
            job_timeout=self.QUEUES[queue_name]['timeout']
        )

        return job.id

    def get_job_status(self, job_id: str):
        """Get job status"""
        import rq
        job = rq.job.Job.fetch(job_id, connection=self.redis_conn)
        return {
            "id": job.id,
            "status": job.get_status(),
            "result": job.result,
            "error": job.exc_info if job.is_failed else None
        }

```

---

## 🔄 Part 2: Task Definitions untuk Setiap Modul

### 1. Keyword Discovery Task

```python
from rq import Queue
from rq.job import Job

class KeywordDiscoveryTask:
    """
    Task untuk discover keywords dari SERP (Autosuggest, Related, PAA, top terms)
    """

    @staticmethod
    async def execute(
        competitor_domains: list,
        job_id: str = None
    ) -> dict:
        """
        Extract keywords dari list domains

        Args:
            competitor_domains: ["competitor1.com", "competitor2.com"]
            job_id: RQ job ID untuk tracking

        Returns:
            {
                "keywords": [...],
                "total_count": 1000,
                "domains_processed": 10,
                "job_id": job_id,
                "next_queue": "deduplication"
            }
        """

        from keyword_discovery import KeywordDiscovery
        import asyncio

        kd = KeywordDiscovery(
            throttle_ms=int(os.getenv("SERP_THROTTLE_MS", "500")),
            search_engine=os.getenv("SEARCH_ENGINE", "google")
        )

        all_keywords = []

        print(f"[KEYWORDS_DISCOVERY {job_id}] Starting discovery from {len(competitor_domains)} seeds/domains...")

        for domain in competitor_domains:
            try:
                print(f"[KEYWORDS_DISCOVERY {job_id}] Discovering from {domain}...")
                candidates = await kd.collect(domain)
                all_keywords.extend(candidates)

                print(f"[KEYWORDS_DISCOVERY {job_id}] ✓ Got {len(candidates)} keywords from {domain}")

            except Exception as e:
                print(f"[KEYWORDS_DISCOVERY {job_id}] ✗ Error: {str(e)}")
                continue

        print(f"[KEYWORDS_DISCOVERY {job_id}] Complete! Total: {len(all_keywords)} keywords")

        return {
            "keywords": all_keywords,
            "total_count": len(all_keywords),
            "domains_processed": len(competitor_domains),
            "job_id": job_id,
            "timestamp": datetime.now().isoformat(),
            "next_queue": "deduplication"
        }

```

### 2. Deduplication Task

```python
class DeduplicationTask:
    """
    Task untuk deduplicate + score keywords
    """

    @staticmethod
    def execute(
        discovery_result: dict,
        job_id: str = None
    ) -> dict:
        """
        Deduplicate keywords dan calculate opportunity score

        Args:
            discovery_result: Output dari Keyword Discovery
            job_id: RQ job ID

        Returns:
            {
                "keywords": [...],  # Deduplicated & scored
                "original_count": 1000,
                "deduplicated_count": 600,
                "dedup_rate": 40,
                "high_opportunity_count": 120,
                "job_id": job_id,
                "next_queue": "serp_collection"
            }
        """

        import pandas as pd

        print(f"[DEDUPLICATION {job_id}] Starting...")

        keywords = discovery_result['keywords']
        print(f"[DEDUPLICATION {job_id}] Deduplicating {len(keywords)} keywords...")

        # Convert to DataFrame
        df = pd.DataFrame(keywords)

        # Step 1: Remove exact duplicates
        df = df.drop_duplicates(subset=['keyword'])
        print(f"[DEDUPLICATION {job_id}] After dedup: {len(df)} keywords")

        # Step 2: Keep highest volume per keyword
        df = df.sort_values('monthly_volume', ascending=False).drop_duplicates(subset=['keyword'])

        # Step 3: Calculate opportunity score
        df['opportunity_score'] = (
            (df['monthly_volume'] / (df['keyword_difficulty'] + 1)) *
            df['intent'].map({
                'commercial': 1.5,
                'transactional': 1.4,
                'informational': 1.0,
                'navigational': 0.8
            }).fillna(1.0)
        )

        # Step 4: Sort by opportunity score
        df = df.sort_values(
            by=['opportunity_score', 'monthly_volume', 'keyword_difficulty'],
            ascending=[False, False, True]
        )

        # Save to CSV
        output_file = f"output/target_keywords_{job_id}.csv"
        df.to_csv(output_file, index=False)
        print(f"[DEDUPLICATION {job_id}] Saved to {output_file}")

        # High opportunity filter (top 20%)
        high_opp = df[df['opportunity_score'] > df['opportunity_score'].quantile(0.8)]

        return {
            "keywords": df.to_dict('records'),
            "high_opportunity_keywords": high_opp.to_dict('records'),
            "original_count": len(keywords),
            "deduplicated_count": len(df),
            "dedup_rate": (1 - len(df) / len(keywords)) * 100,
            "high_opportunity_count": len(high_opp),
            "csv_file": output_file,
            "job_id": job_id,
            "timestamp": datetime.now().isoformat(),
            "next_queue": "serp_collection"
        }

```

### 3. SERP Collection Task (Per Keyword)

```python
class SerpCollectionTask:
    """
    Task untuk scrape SERP data per keyword

    Ini run PARALLEL untuk banyak keywords
    """

    @staticmethod
    async def execute(
        keyword_data: dict,
        job_id: str = None
    ) -> dict:
        """
        Collect SERP data untuk single keyword

        Args:
            keyword_data: {
                "keyword": "...",
                "monthly_volume": 1000,
                "keyword_difficulty": 45,
                "opportunity_score": 52
            }
            job_id: RQ job ID

        Returns:
            {
                "keyword": "...",
                "serp_data": {
                    "organic_results": [...],
                    "ai_overview": {...},
                    "paa": [...],
                    "featured_snippet": {...},
                    "knowledge_panel": {...},
                    "json_ld_schemas": [...]
                },
                "job_id": job_id,
                "next_queue": "tone_detection"
            }
        """

        keyword = keyword_data['keyword']
        print(f"[SERP_COLLECTION {job_id}] Scraping SERP for: {keyword}")

        try:
            # Use Scrapling API atau custom scraper
            serp_data = await scrape_serp_data(keyword)

            print(f"[SERP_COLLECTION {job_id}] ✓ Got SERP data for: {keyword}")

            return {
                "keyword": keyword,
                "keyword_data": keyword_data,
                "serp_data": serp_data,
                "job_id": job_id,
                "timestamp": datetime.now().isoformat(),
                "next_queue": "tone_detection"
            }

        except Exception as e:
            print(f"[SERP_COLLECTION {job_id}] ✗ Error for {keyword}: {str(e)}")

            return {
                "keyword": keyword,
                "error": str(e),
                "job_id": job_id,
                "timestamp": datetime.now().isoformat(),
                "status": "failed"
            }

```

### 4. Tone Detection Task

```python
class ToneDetectionTask:
    """
    Task untuk detect tone dari SERP data
    """

    @staticmethod
    async def execute(
        serp_result: dict,
        job_id: str = None
    ) -> dict:
        """
        Extract tone dari top 3 articles

        Args:
            serp_result: Output dari SERP collection
            job_id: RQ job ID

        Returns:
            {
                "keyword": "...",
                "tone_profile": {...},
                "job_id": job_id,
                "next_queue": "content_generation"
            }
        """

        keyword = serp_result['keyword']
        print(f"[TONE_DETECTION {job_id}] Analyzing tone for: {keyword}")

        try:
            from tone_analyzer import ToneAnalyzer

            tone_profile = await ToneAnalyzer.analyze_from_serp(
                serp_result['serp_data']
            )

            print(f"[TONE_DETECTION {job_id}] ✓ Detected tone: {tone_profile['tone']}")

            return {
                "keyword": keyword,
                "serp_result": serp_result,
                "tone_profile": tone_profile,
                "job_id": job_id,
                "timestamp": datetime.now().isoformat(),
                "next_queue": "content_generation"
            }

        except Exception as e:
            print(f"[TONE_DETECTION {job_id}] ✗ Error: {str(e)}")

            return {
                "keyword": keyword,
                "error": str(e),
                "job_id": job_id,
                "status": "failed"
            }

```

### 5. Content Generation Task

```python
class ContentGenerationTask:
    """
    Task untuk generate artikel dengan tone constraints
    """

    @staticmethod
    async def execute(
        tone_result: dict,
        ai_provider: str = "gemini",
        job_id: str = None
    ) -> dict:
        """
        Generate article dengan E-E-A-T signals + tone matching

        Args:
            tone_result: Output dari tone detection
            ai_provider: "gemini" atau "chatgpt"
            job_id: RQ job ID

        Returns:
            {
                "keyword": "...",
                "article": {
                    "title": "...",
                    "content": "...",
                    "excerpt": "...",
                    "metadata": {...}
                },
                "job_id": job_id,
                "next_queue": "image_generation"
            }
        """

        keyword = tone_result['keyword']
        tone_profile = tone_result['tone_profile']

        print(f"[CONTENT_GENERATION {job_id}] Generating article for: {keyword}")

        try:
            # Build prompt dengan tone constraints
            prompt = build_article_prompt(
                keyword=keyword,
                tone_profile=tone_profile,
                serp_data=tone_result['serp_result']['serp_data']
            )

            # Generate dengan AI provider
            if ai_provider == "gemini":
                article = await generate_with_gemini(prompt)
            elif ai_provider == "chatgpt":
                article = await generate_with_chatgpt(prompt)

            print(f"[CONTENT_GENERATION {job_id}] ✓ Generated {len(article['content'])} chars")

            return {
                "keyword": keyword,
                "tone_result": tone_result,
                "article": article,
                "job_id": job_id,
                "timestamp": datetime.now().isoformat(),
                "next_queue": "image_generation"
            }

        except Exception as e:
            print(f"[CONTENT_GENERATION {job_id}] ✗ Error: {str(e)}")

            return {
                "keyword": keyword,
                "error": str(e),
                "job_id": job_id,
                "status": "failed"
            }

```

### 6. Image Generation Task

```python
class ImageGenerationTask:
    """
    Task untuk generate featured image dengan Banana AI
    """

    @staticmethod
    async def execute(
        content_result: dict,
        job_id: str = None
    ) -> dict:
        """
        Generate featured image yang match dengan artikel

        Args:
            content_result: Output dari content generation
            job_id: RQ job ID

        Returns:
            {
                "keyword": "...",
                "image": {
                    "url": "...",
                    "base64": "...",
                    "metadata": {...}
                },
                "job_id": job_id,
                "next_queue": "wordpress_publishing"
            }
        """

        keyword = content_result['keyword']
        article = content_result['article']
        tone_profile = content_result['tone_result']['tone_profile']

        print(f"[IMAGE_GENERATION {job_id}] Generating image for: {keyword}")

        try:
            from image_generator import BananaImagePromptGenerator, BananaAIImageGenerator

            # Step 1: Generate optimized prompt
            prompt_gen = BananaImagePromptGenerator()
            image_prompt = prompt_gen.generate_prompt({
                "keyword": keyword,
                "title": article['title'],
                "excerpt": article['excerpt'],
                "tone": tone_profile['tone'],
                "mood": tone_profile['mood'],
                "intent": content_result['tone_result']['serp_result']['keyword_data'].get('intent')
            })

            # Step 2: Generate image
            image_gen = BananaAIImageGenerator(os.getenv("BANANA_API_KEY"))
            image_result = await image_gen.generate_image(image_prompt)

            print(f"[IMAGE_GENERATION {job_id}] ✓ Generated image")

            return {
                "keyword": keyword,
                "content_result": content_result,
                "image": image_result,
                "job_id": job_id,
                "timestamp": datetime.now().isoformat(),
                "next_queue": "wordpress_publishing"
            }

        except Exception as e:
            print(f"[IMAGE_GENERATION {job_id}] ✗ Error: {str(e)}")

            return {
                "keyword": keyword,
                "error": str(e),
                "job_id": job_id,
                "status": "failed"
            }

```

### 7. WordPress Publishing Task

```python
class WordPressPublishingTask:
    """
    Task untuk publish artikel ke WordPress

    Penting: Scheduled untuk exactly 1 article per day
    """

    @staticmethod
    async def execute(
        image_result: dict,
        wordpress_config: dict,
        job_id: str = None
    ) -> dict:
        """
        Publish artikel + image ke WordPress

        Args:
            image_result: Output dari image generation
            wordpress_config: WordPress credentials
            job_id: RQ job ID

        Returns:
            {
                "keyword": "...",
                "post_id": 12345,
                "post_url": "https://...",
                "status": "published",
                "job_id": job_id
            }
        """

        keyword = image_result['keyword']
        article = image_result['content_result']['article']
        image = image_result['image']

        print(f"[WORDPRESS_PUBLISHING {job_id}] Publishing: {keyword}")

        try:
            from wordpress_publisher import WordPressPublisher

            publisher = WordPressPublisher(
                site_url=wordpress_config['site_url'],
                username=wordpress_config['username'],
                app_password=wordpress_config['app_password']
            )

            result = await publisher.publish_article(
                article_data=article,
                image_base64=image['image_base64'],
                image_filename=f"{keyword.replace(' ', '-')}-featured.jpg",
                publish=True
            )

            print(f"[WORDPRESS_PUBLISHING {job_id}] ✓ Published: {result['post_url']}")

            return {
                "keyword": keyword,
                "post_id": result['post_id'],
                "post_url": result['post_url'],
                "featured_image_id": result['featured_image_id'],
                "status": "published",
                "job_id": job_id,
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            print(f"[WORDPRESS_PUBLISHING {job_id}] ✗ Error: {str(e)}")

            return {
                "keyword": keyword,
                "error": str(e),
                "job_id": job_id,
                "status": "failed",
                "timestamp": datetime.now().isoformat()
            }

```

---

## 🔗 Part 3: Job Chaining & Flow Control

```python
class JobOrchestrator:
    """
    Orchestrate job pipeline dengan automatic chaining
    """

    def __init__(self, queue_manager: QueueManager):
        self.queue_manager = queue_manager
        self.job_history = {}

    async def start_extraction_pipeline(
        self,
        competitor_domains: list
    ) -> str:
        """
        Start complete pipeline dari Keyword Discovery

        Returns: Pipeline ID untuk tracking
        """

        import uuid
        from datetime import datetime

        pipeline_id = str(uuid.uuid4())
        print(f"\n{'='*60}")
        print(f"🚀 STARTING PIPELINE: {pipeline_id}")
        print(f"{'='*60}\n")

        # Step 1: Enqueue Keyword Discovery
        print(f"[PIPELINE {pipeline_id}] Enqueueing Keyword Discovery...")

        moz_job = self.queue_manager.enqueue_job(
            "keywords_discovery",
            KeywordDiscoveryTask.execute,
            competitor_domains=competitor_domains,
            job_id=pipeline_id
        )

        print(f"[PIPELINE {pipeline_id}] ✓ Keyword Discovery job enqueued: {moz_job}")

        # Store in history
        self.job_history[pipeline_id] = {
            "started_at": datetime.now().isoformat(),
            "status": "running",
            "jobs": {
                "keywords_discovery": moz_job
            },
            "stage": "keywords_discovery"
        }

        # Setup job callback chain
        self._setup_job_callback(
            job_id=moz_job,
            next_func=self._handle_discovery_completion,
            pipeline_id=pipeline_id
        )

        return pipeline_id

    def _setup_job_callback(self, job_id: str, next_func, pipeline_id: str):
        """
        Setup callback ketika job selesai
        """
        import time
        import threading

        def monitor_and_chain():
            """Background thread untuk monitor job completion"""
            while True:
                status = self.queue_manager.get_job_status(job_id)

                if status['status'] == 'finished':
                    # Job selesai, execute next function
                    result = status['result']
                    next_func(result, pipeline_id)
                    break
                elif status['status'] == 'failed':
                    print(f"❌ Job {job_id} failed: {status['error']}")
                    self.job_history[pipeline_id]['status'] = 'failed'
                    break

                time.sleep(5)  # Check setiap 5 detik

        # Start monitoring in background
        thread = threading.Thread(target=monitor_and_chain, daemon=True)
        thread.start()

    def _handle_discovery_completion(self, discovery_result: dict, pipeline_id: str):
        """
        Handler ketika Keyword Discovery selesai
        Enqueue deduplication task
        """

        print(f"\n[PIPELINE {pipeline_id}] Keyword Discovery complete!")
        print(f"  → Total keywords: {discovery_result['total_count']}")

        # Enqueue deduplication
        dedup_job = self.queue_manager.enqueue_job(
            "deduplication",
            DeduplicationTask.execute,
            discovery_result=discovery_result,
            job_id=pipeline_id
        )

        self.job_history[pipeline_id]['jobs']['deduplication'] = dedup_job
        self._setup_job_callback(dedup_job, self._handle_dedup_completion, pipeline_id)

    def _handle_dedup_completion(self, dedup_result: dict, pipeline_id: str):
        """
        Handler ketika deduplication selesai
        Enqueue parallel SERP collection tasks
        """

        print(f"\n[PIPELINE {pipeline_id}] Deduplication complete!")
        print(f"  → Deduplicated: {dedup_result['deduplicated_count']} keywords")
        print(f"  → High opportunity: {dedup_result['high_opportunity_count']} keywords")

        # Enqueue SERP collection untuk SETIAP keyword
        keywords = dedup_result['high_opportunity_keywords']  # Fokus di high opportunity saja
        serp_jobs = []

        print(f"\n[PIPELINE {pipeline_id}] Enqueueing {len(keywords)} SERP collection tasks (PARALLEL)...")

        for keyword_data in keywords:
            serp_job = self.queue_manager.enqueue_job(
                "serp_collection",
                SerpCollectionTask.execute,
                keyword_data=keyword_data,
                job_id=pipeline_id
            )
            serp_jobs.append(serp_job)

        self.job_history[pipeline_id]['jobs']['serp_collection'] = serp_jobs
        self.job_history[pipeline_id]['stage'] = 'serp_collection'

        print(f"[PIPELINE {pipeline_id}] ✓ All {len(serp_jobs)} SERP jobs enqueued")
        print(f"[PIPELINE {pipeline_id}] 📊 SERP collection running in parallel...\n")

        # Monitor semua SERP jobs
        self._monitor_multiple_jobs(serp_jobs, self._handle_serp_batch_completion, pipeline_id)

    def _monitor_multiple_jobs(self, job_ids: list, callback_func, pipeline_id: str):
        """
        Monitor multiple jobs dan execute callback ketika semua selesai
        """
        import time
        import threading

        def monitor_all():
            completed = 0
            results = []

            while completed < len(job_ids):
                for job_id in job_ids:
                    status = self.queue_manager.get_job_status(job_id)

                    if status['status'] == 'finished':
                        results.append(status['result'])
                        job_ids.remove(job_id)
                        completed += 1
                        print(f"[PIPELINE {pipeline_id}] ✓ SERP job complete ({completed}/{len(job_ids) + completed})")
                    elif status['status'] == 'failed':
                        print(f"[PIPELINE {pipeline_id}] ✗ SERP job failed")
                        job_ids.remove(job_id)
                        completed += 1

                time.sleep(5)

            # Semua jobs selesai
            callback_func(results, pipeline_id)

        thread = threading.Thread(target=monitor_all, daemon=True)
        thread.start()

    def _handle_serp_batch_completion(self, serp_results: list, pipeline_id: str):
        """
        Handler ketika SEMUA SERP collection selesai
        Enqueue parallel tone detection tasks
        """

        print(f"\n[PIPELINE {pipeline_id}] All SERP collection complete!")
        print(f"  → Completed: {len(serp_results)} keywords")

        # Filter successful results
        successful = [r for r in serp_results if r.get('status') != 'failed']

        print(f"\n[PIPELINE {pipeline_id}] Enqueueing {len(successful)} tone detection tasks (PARALLEL)...")

        tone_jobs = []
        for serp_result in successful:
            tone_job = self.queue_manager.enqueue_job(
                "tone_detection",
                ToneDetectionTask.execute,
                serp_result=serp_result,
                job_id=pipeline_id
            )
            tone_jobs.append(tone_job)

        self.job_history[pipeline_id]['jobs']['tone_detection'] = tone_jobs
        self.job_history[pipeline_id]['stage'] = 'tone_detection'

        print(f"[PIPELINE {pipeline_id}] ✓ All {len(tone_jobs)} tone detection jobs enqueued")
        print(f"[PIPELINE {pipeline_id}] 🎭 Tone detection running in parallel...\n")

        self._monitor_multiple_jobs(tone_jobs, self._handle_tone_batch_completion, pipeline_id)

    def _handle_tone_batch_completion(self, tone_results: list, pipeline_id: str):
        """
        Handler ketika SEMUA tone detection selesai
        Enqueue parallel content generation tasks
        """

        print(f"\n[PIPELINE {pipeline_id}] All tone detection complete!")
        print(f"  → Completed: {len(tone_results)} keywords")

        successful = [r for r in tone_results if r.get('status') != 'failed']

        print(f"\n[PIPELINE {pipeline_id}] Enqueueing {len(successful)} content generation tasks (PARALLEL)...")

        content_jobs = []
        for tone_result in successful:
            content_job = self.queue_manager.enqueue_job(
                "content_generation",
                ContentGenerationTask.execute,
                tone_result=tone_result,
                ai_provider=os.getenv("AI_PROVIDER", "gemini"),
                job_id=pipeline_id
            )
            content_jobs.append(content_job)

        self.job_history[pipeline_id]['jobs']['content_generation'] = content_jobs
        self.job_history[pipeline_id]['stage'] = 'content_generation'

        print(f"[PIPELINE {pipeline_id}] ✓ All {len(content_jobs)} content jobs enqueued")
        print(f"[PIPELINE {pipeline_id}] ✍️  Content generation running in parallel...\n")

        self._monitor_multiple_jobs(content_jobs, self._handle_content_batch_completion, pipeline_id)

    def _handle_content_batch_completion(self, content_results: list, pipeline_id: str):
        """
        Handler ketika SEMUA content generation selesai
        Enqueue parallel image generation tasks
        """

        print(f"\n[PIPELINE {pipeline_id}] All content generation complete!")
        print(f"  → Generated: {len(content_results)} articles")

        successful = [r for r in content_results if r.get('status') != 'failed']

        print(f"\n[PIPELINE {pipeline_id}] Enqueueing {len(successful)} image generation tasks (PARALLEL)...")

        image_jobs = []
        for content_result in successful:
            image_job = self.queue_manager.enqueue_job(
                "image_generation",
                ImageGenerationTask.execute,
                content_result=content_result,
                job_id=pipeline_id
            )
            image_jobs.append(image_job)

        self.job_history[pipeline_id]['jobs']['image_generation'] = image_jobs
        self.job_history[pipeline_id]['stage'] = 'image_generation'

        print(f"[PIPELINE {pipeline_id}] ✓ All {len(image_jobs)} image jobs enqueued")
        print(f"[PIPELINE {pipeline_id}] 🎨 Image generation running in parallel...\n")

        self._monitor_multiple_jobs(image_jobs, self._handle_image_batch_completion, pipeline_id)

    def _handle_image_batch_completion(self, image_results: list, pipeline_id: str):
        """
        Handler ketika SEMUA image generation selesai

        Important: Enqueue WordPress publishing ke daily scheduler queue
        bukan langsung ke publishing queue
        """

        print(f"\n[PIPELINE {pipeline_id}] All image generation complete!")
        print(f"  → Generated: {len(image_results)} images")

        successful = [r for r in image_results if r.get('status') != 'failed']

        print(f"\n[PIPELINE {pipeline_id}] ⏸️  Holding articles for daily publishing...")
        print(f"[PIPELINE {pipeline_id}] 📋 {len(successful)} articles ready to publish\n")

        # Store articles untuk daily scheduler
        self.job_history[pipeline_id]['articles_ready'] = successful
        self.job_history[pipeline_id]['stage'] = 'waiting_for_scheduler'

        # Ini akan di-handle oleh daily scheduler (lihat Part 4)

```

---

## ⏰ Part 4: Daily Publishing Scheduler

```python
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import datetime

class DailyPublishingScheduler:
    """
    Publish exactly 1 artikel per hari pada jam tertentu

    Default: 9 AM setiap hari
    """

    def __init__(self, queue_manager: QueueManager, orchestrator: JobOrchestrator):
        self.queue_manager = queue_manager
        self.orchestrator = orchestrator
        self.scheduler = BackgroundScheduler()

    def start(self):
        """
        Start daily publishing scheduler
        """

        # Schedule publish task setiap hari jam 9 AM
        self.scheduler.add_job(
            func=self.publish_daily,
            trigger=CronTrigger(hour=9, minute=0),  # 9 AM every day
            id="daily_publisher",
            name="Publish 1 article per day",
            replace_existing=True
        )

        self.scheduler.start()
        print("✅ Daily publishing scheduler started (9 AM every day)")

    def publish_daily(self):
        """
        Execute daily publishing task

        Logic:
        1. Get next ready article dari orchestrator
        2. Publish ke WordPress
        3. Move to next article
        """

        print(f"\n{'='*60}")
        print(f"📅 DAILY PUBLISHING: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")

        # Get all pipelines dengan articles ready
        pipelines_with_articles = [
            (pid, data) for pid, data in self.orchestrator.job_history.items()
            if data.get('articles_ready') and len(data['articles_ready']) > 0
        ]

        if not pipelines_with_articles:
            print("❌ No articles ready for publishing!")
            return

        # Get first article dari first pipeline
        pipeline_id, pipeline_data = pipelines_with_articles[0]
        articles = pipeline_data['articles_ready']

        if not articles:
            print("❌ No articles in queue!")
            return

        # Get next article
        article_to_publish = articles.pop(0)

        print(f"[SCHEDULER] Publishing article: {article_to_publish['keyword']}")

        # Enqueue WordPress publishing
        wp_config = {
            "site_url": os.getenv("WORDPRESS_SITE_URL"),
            "username": os.getenv("WORDPRESS_USERNAME"),
            "app_password": os.getenv("WORDPRESS_APP_PASSWORD")
        }

        wp_job = self.queue_manager.enqueue_job(
            "wordpress_publishing",
            WordPressPublishingTask.execute,
            image_result=article_to_publish,
            wordpress_config=wp_config,
            job_id=pipeline_id
        )

        print(f"[SCHEDULER] ✓ Published! Job: {wp_job}\n")

        # Update articles_ready
        if not articles:
            pipeline_data['articles_ready'] = []

    def stop(self):
        """Stop scheduler"""
        self.scheduler.shutdown()

```

---

## 🚀 Part 5: Complete Startup & Usage

```python
# main.py

import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

async def main():
    """
    Complete startup script
    """

    # Initialize queue manager
    queue_manager = QueueManager(
        redis_url=os.getenv("REDIS_URL", "redis://localhost:6379")
    )

    # Initialize orchestrator
    orchestrator = JobOrchestrator(queue_manager)

    # Initialize daily scheduler
    scheduler = DailyPublishingScheduler(queue_manager, orchestrator)
    scheduler.start()

    # Start workers (run in separate terminal/process)
    print("\n" + "="*60)
    print("🔧 WORKER SETUP")
    print("="*60)
    print("""
    Jalankan workers di terminal terpisah:

    # Worker untuk Keyword Discovery
    rq worker keywords_discovery -u redis://localhost:6379

    # Workers untuk SERP collection (paralel)
    rq worker serp_collection -u redis://localhost:6379 &
    rq worker serp_collection -u redis://localhost:6379 &
    rq worker serp_collection -u redis://localhost:6379 &

    # Workers untuk tone detection (paralel)
    rq worker tone_detection -u redis://localhost:6379 &
    rq worker tone_detection -u redis://localhost:6379 &

    # Workers untuk content generation (paralel)
    rq worker content_generation -u redis://localhost:6379 &
    rq worker content_generation -u redis://localhost:6379 &

    # Workers untuk image generation (paralel)
    rq worker image_generation -u redis://localhost:6379 &
    rq worker image_generation -u redis://localhost:6379 &

    # Worker untuk WordPress publishing
    rq worker wordpress_publishing -u redis://localhost:6379
    """)

    # Start extraction pipeline
    print("\n" + "="*60)
    print("🚀 STARTING PIPELINE")
    print("="*60 + "\n")

    competitor_domains = [
        "competitor1.com",
        "competitor2.com",
        "competitor3.com"
    ]

    pipeline_id = await orchestrator.start_extraction_pipeline(
        competitor_domains=competitor_domains
    )

    print(f"\n✅ Pipeline started with ID: {pipeline_id}")
    print(f"📊 Monitor progress in another terminal: rq info -u redis://localhost:6379")

    # Keep running
    try:
        while True:
            await asyncio.sleep(60)
            # Check pipeline status
            status = orchestrator.job_history.get(pipeline_id, {})
            print(f"[PIPELINE {pipeline_id}] Stage: {status.get('stage', 'unknown')}")

    except KeyboardInterrupt:
        print("\n\n⏹️  Shutting down...")
        scheduler.stop()

if __name__ == "__main__":
    asyncio.run(main())

```

---

## ⚙️ Configuration (.env)

```env
# Redis
REDIS_URL=redis://localhost:6379

# SERP Discovery
SERP_THROTTLE_MS=500
SEARCH_ENGINE=google

# AI Providers
AI_PROVIDER=gemini
GEMINI_API_KEY=your_key
CHATGPT_API_KEY=your_key

# Banana AI
BANANA_API_KEY=your_key

# WordPress
WORDPRESS_SITE_URL=https://yourblog.com
WORDPRESS_USERNAME=admin
WORDPRESS_APP_PASSWORD=xxxx

# Scheduler
PUBLISHING_HOUR=9  # 9 AM
PUBLISHING_MINUTE=0
```

---

## 📊 Data Flow Visualization

```
Time: 0s  - Keyword Discovery collecting seeds
Time: 30s - Deduplication starts
Time: 60s - SERP scraping (5 jobs parallel)
          - Keyword Discovery still collecting...
Time: 120s- Tone detection (5 jobs parallel)
          - SERP still scraping...
          - Content generation waiting...
Time: 180s- Content generation (5 jobs parallel)
          - Tone detection still running...
          - Images waiting...
Time: 240s- Image generation (5 jobs parallel)
          - Content generation still running...
Time: 300s- All complete! Waiting for scheduler
Time: 9AM (next day) - Publish article #1 to WordPress
Time: 9AM (day 2) - Publish article #2 to WordPress
...
```

**Result:** No waiting, parallel processing, 1 article per day published!

---

## 🎯 Benefits

✅ **No module blocking** - Keyword Discovery tetap jalan sementara SERP running
✅ **Parallel processing** - 3-5 SERP jobs, tone jobs, content jobs simultaneously
✅ **Consistent publishing** - Exactly 1 article per day (9 AM default)
✅ **Scalable** - Add more workers untuk speed up
✅ **Monitoring** - rq dashboard untuk track all jobs
✅ **Resilient** - Failed jobs bisa di-retry manually
✅ **Cost effective** - Distributed processing

---

*Production-Ready Queue Orchestration System*
