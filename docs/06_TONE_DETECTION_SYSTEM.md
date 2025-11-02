# Tone Detection & Consistency System

## Complete Tone Detection dari Google Ranking

---

## 📋 Overview

Sistem untuk auto-detect tone/mood/atmosphere dari top 3 Google ranking articles, memastikan artikel + gambar + overall content **match dengan apa yang Google rankingkan**.

---

## 🎯 Part 1: SERP-Based Tone Detection

### Core Concept

Extract tone langsung dari **top 3 ranking articles**, bukan guess:

```python
async def extract_tone_from_serp(serp_data: dict) -> dict:
    """
    BEST APPROACH: Analyze top 3 ranking articles

    Why this works:
    1. Langsung dari apa yang Google rankingkan
    2. Natural language dari actual competitors
    3. Tone yang proven untuk keyword tersebut
    4. Minimize guessing, maximize accuracy
    """

    # Step 1: Get top 3 organic results
    top_3 = serp_data.get('organic_results', [])[:3]

    if not top_3:
        # Fallback ke intent-based
        return get_tone_from_intent(serp_data.get('intent'))

    # Step 2: Scrape & analyze each
    analyses = []
    for article in top_3:
        content = await scrape_with_retry(article['url'])
        analysis = analyze_tone_markers(content)
        analyses.append(analysis)

    # Step 3: Merge & determine dominant tone
    dominant = merge_tone_analyses(analyses)

    return dominant
```

### Tone Markers to Extract

```python
class ToneMarkers:
    """
    Specific markers untuk detect tone dari content
    """

    # Formality indicators
    FORMALITY = {
        "passive_voice": {
            "pattern": r"was|were|been|is being",
            "weight": +5,  # Increases formality
            "description": "Passive voice = more formal"
        },
        "contractions": {
            "pattern": r"\bn't\b|\b'll\b|\b're\b|\b've\b",
            "weight": -8,  # Decreases formality
            "description": "Contractions = less formal"
        },
        "complex_words": {
            "pattern": r"\b[a-z]{10,}\b",
            "weight": +3,
            "description": "Long words = more formal"
        },
        "academic_markers": {
            "pattern": r"\b(however|therefore|moreover|furthermore|consequently)\b",
            "weight": +12,
            "description": "Academic transitions = formal"
        },
        "personal_pronouns": {
            "pattern": r"\b(I|we|me|us|my|our)\b",
            "weight": -6,
            "description": "Personal pronouns = less formal"
        },
        "slang": {
            "pattern": r"\b(gonna|wanna|gotta|kinda|sorta|ain't)\b",
            "weight": -15,
            "description": "Slang = informal"
        }
    }

    # Tone indicators
    TONE = {
        "authoritative": {
            "keywords": [
                "research shows", "studies indicate", "proven",
                "established", "expert", "authority", "verified",
                "evidence demonstrates", "data shows"
            ],
            "weight": +1
        },
        "helpful": {
            "keywords": [
                "help", "guide", "explain", "step by step",
                "easy", "simple", "beginner", "learn",
                "understand", "discover", "how to"
            ],
            "weight": +1
        },
        "friendly": {
            "keywords": [
                "great", "awesome", "cool", "love",
                "amazing", "exciting", "wonderful", "fantastic",
                "hey", "you", "we", "let's"
            ],
            "weight": +1
        },
        "urgent": {
            "keywords": [
                "now", "immediately", "asap", "urgent",
                "limited", "exclusive", "don't miss",
                "act now", "today only"
            ],
            "weight": +1
        },
        "technical": {
            "keywords": [
                "algorithm", "implementation", "architecture",
                "framework", "protocol", "configuration",
                "API", "endpoint", "parameter"
            ],
            "weight": +1
        }
    }

    # Mood indicators
    MOOD = {
        "optimistic": ["will", "can", "success", "achieve", "growth"],
        "cautious": ["however", "but", "although", "caution", "risk"],
        "empathetic": ["understand", "feel", "experience", "relate", "know"],
        "professional": ["recommend", "suggest", "ensure", "maintain", "consider"]
    }
```

### Analysis Algorithm

```python
class ToneAnalyzer:

    async def analyze_article(self, content: str, url: str) -> dict:
        """
        Complete tone analysis untuk single article
        """

        # 1. Calculate formality score
        formality_score = self._calculate_formality(content)

        # 2. Identify tone markers
        tone_scores = self._calculate_tone_scores(content)

        # 3. Identify mood indicators
        mood_scores = self._calculate_mood_scores(content)

        # 4. Analyze structure
        structure = self._analyze_structure(content)

        # 5. Determine final classification
        result = {
            "formality_score": formality_score,  # 0-100
            "tone": self._get_dominant_tone(tone_scores),
            "mood": self._get_dominant_mood(mood_scores),
            "atmosphere": "formal" if formality_score > 70 else ("informal" if formality_score < 40 else "mixed"),
            "language_style": self._get_language_style(formality_score, tone_scores),
            "readability_level": self._get_readability_level(structure),
            "style_signals": {
                "use_contractions": formality_score < 50,
                "use_emojis": "🎉" in content or "😊" in content,
                "use_exclamation_marks": (content.count("!") / len(content.split())) > 0.02,
                "sentence_complexity": "complex" if structure["avg_sentence_length"] > 20 else "simple",
                "paragraph_length": "long" if structure["avg_paragraph_length"] > 150 else "short",
                "question_frequency": (content.count("?") / len(content.split())) * 100
            },
            "scores_detailed": {
                "formality": formality_score,
                "tone": tone_scores,
                "mood": mood_scores
            },
            "source": url
        }

        return result

    def _calculate_formality(self, text: str) -> float:
        """
        Score formality 0-100

        Algorithm:
        - Start with base 50
        - Add/subtract points based on formality markers
        - Clamp to 0-100
        """

        score = 50.0

        # Process each marker
        for marker_name, marker_config in ToneMarkers.FORMALITY.items():
            pattern = marker_config["pattern"]
            weight = marker_config["weight"]

            matches = len(re.findall(pattern, text, re.IGNORECASE))
            score += (matches * weight * 0.1)  # Scale down to prevent overflow

        # Normalize by text length
        words = len(text.split())
        if words > 0:
            score = score / (words / 500)  # Normalize to 500-word article

        # Clamp to 0-100
        return max(0, min(100, score))

    def _calculate_tone_scores(self, text: str) -> dict:
        """
        Score each tone type
        """

        text_lower = text.lower()
        tone_scores = {}

        for tone_type, config in ToneMarkers.TONE.items():
            keywords = config["keywords"]
            count = sum(1 for kw in keywords if kw in text_lower)

            # Normalize by text length
            words = len(text.split())
            score = (count / words * 100) if words > 0 else 0

            tone_scores[tone_type] = min(100, score * 10)  # Scale to 0-100

        return tone_scores

    def _get_dominant_tone(self, tone_scores: dict) -> str:
        """
        Get highest scoring tone
        """
        if not tone_scores:
            return "professional"

        return max(tone_scores, key=tone_scores.get)

    def _analyze_structure(self, text: str) -> dict:
        """
        Analyze text structure
        """

        paragraphs = text.split('\n\n')
        sentences = re.split(r'[.!?]+', text)

        return {
            "num_paragraphs": len(paragraphs),
            "num_sentences": len(sentences),
            "avg_paragraph_length": sum(len(p.split()) for p in paragraphs) / len(paragraphs) if paragraphs else 0,
            "avg_sentence_length": sum(len(s.split()) for s in sentences) / len(sentences) if sentences else 0,
            "avg_word_length": sum(len(w) for p in paragraphs for w in p.split()) / sum(len(p.split()) for p in paragraphs) if paragraphs else 0
        }

    def _get_readability_level(self, structure: dict) -> str:
        """
        Determine readability level (Flesch-Kincaid style)
        """

        avg_sent = structure["avg_sentence_length"]
        avg_para = structure["avg_paragraph_length"]
        avg_word = structure["avg_word_length"]

        # Score based on all metrics
        score = (avg_sent / 30) * 30 + (avg_para / 250) * 30 + (avg_word / 6) * 40

        if score < 40:
            return "beginner"
        elif score > 70:
            return "advanced"
        else:
            return "intermediate"

```

### Merge Multiple Analyses

```python
def merge_tone_analyses(analyses: list) -> dict:
    """
    Combine analyses dari top 3 articles

    Strategy: Vote untuk dominant tone, average untuk scores
    """

    if not analyses:
        return get_default_tone()

    from collections import Counter

    # Voting for categorical data
    tones = [a['tone'] for a in analyses]
    moods = [a['mood'] for a in analyses]
    atmospheres = [a['atmosphere'] for a in analyses]
    readability = [a['readability_level'] for a in analyses]

    dominant_tone = Counter(tones).most_common(1)[0][0]
    dominant_mood = Counter(moods).most_common(1)[0][0]
    dominant_atmosphere = Counter(atmospheres).most_common(1)[0][0]
    dominant_readability = Counter(readability).most_common(1)[0][0]

    # Averaging for numeric data
    avg_formality = sum(a['formality_score'] for a in analyses) / len(analyses)

    # Merge style signals (majority vote)
    style_signals = {}
    for key in analyses[0]['style_signals'].keys():
        values = [a['style_signals'][key] for a in analyses]

        if isinstance(values[0], bool):
            # Boolean: use majority
            style_signals[key] = sum(values) > len(values) / 2
        elif isinstance(values[0], str):
            # String: use most common
            style_signals[key] = Counter(values).most_common(1)[0][0]
        else:
            # Numeric: use average
            style_signals[key] = sum(values) / len(values)

    return {
        "tone": dominant_tone,
        "mood": dominant_mood,
        "atmosphere": dominant_atmosphere,
        "formality_score": avg_formality,
        "readability_level": dominant_readability,
        "language_style": f"{dominant_tone}, {dominant_mood}",
        "style_signals": style_signals,
        "confidence": len(analyses) / 3 * 100,  # Confidence metric
        "sources": [a['source'] for a in analyses],
        "method": "SERP-based (top 3 ranking articles)"
    }
```

---

## 🔄 Part 2: Fallback to Intent-Based (jika SERP scraping gagal)

```python
class IntentBasedToneDetector:
    """
    Fallback tone detection berdasarkan keyword intent

    Digunakan jika:
    - Cannot scrape top 3 articles
    - Connection timeout
    - Rate limiting issues
    """

    INTENT_TONE_MAP = {
        "commercial": {
            "tone": "conversational",
            "mood": "friendly",
            "atmosphere": "informal",
            "formality_score": 55,
            "language_style": "approachable, persuasive, action-oriented",
            "readability_level": "beginner",
            "use_contractions": True,
            "use_personal_pronouns": True,
            "use_exclamation_marks": True,
            "sentence_complexity": "simple",
            "paragraph_length": "short",
            "rationale": "Commercial = engage buyers, reduce friction"
        },

        "informational": {
            "tone": "professional",
            "mood": "helpful",
            "atmosphere": "formal",
            "formality_score": 72,
            "language_style": "authoritative, educational, clear",
            "readability_level": "intermediate",
            "use_contractions": False,
            "use_personal_pronouns": False,
            "use_exclamation_marks": False,
            "sentence_complexity": "moderate",
            "paragraph_length": "medium",
            "rationale": "Informational = credibility, depth, trust"
        },

        "transactional": {
            "tone": "conversational",
            "mood": "urgent",
            "atmosphere": "informal",
            "formality_score": 50,
            "language_style": "action-focused, supportive, clear",
            "readability_level": "beginner",
            "use_contractions": True,
            "use_personal_pronouns": True,
            "use_exclamation_marks": True,
            "sentence_complexity": "simple",
            "paragraph_length": "short",
            "rationale": "Transactional = reduce friction, encourage action"
        },

        "navigational": {
            "tone": "professional",
            "mood": "helpful",
            "atmosphere": "formal",
            "formality_score": 65,
            "language_style": "direct, clear, informative",
            "readability_level": "intermediate",
            "use_contractions": False,
            "use_personal_pronouns": False,
            "use_exclamation_marks": False,
            "sentence_complexity": "moderate",
            "paragraph_length": "medium",
            "rationale": "Navigational = clarity, findability"
        }
    }

    @staticmethod
    def get_tone_for_intent(intent: str) -> dict:
        """Get fallback tone profile"""
        intent_lower = intent.lower().strip()

        return IntentBasedToneDetector.INTENT_TONE_MAP.get(
            intent_lower,
            IntentBasedToneDetector.INTENT_TONE_MAP["informational"]
        )
```

---

## 🔗 Part 3: Integration to Pipeline

### Complete Workflow

```python
async def get_article_tone_profile(
    keyword_data: dict,
    serp_data: dict,
    timeout: int = 30
) -> dict:
    """
    Get tone profile dengan fallback strategy

    Priority:
    1. SERP-based (top 3 articles) - BEST
    2. Intent-based (fallback)

    Returns: Complete tone profile ready for content generation
    """

    # Try SERP-based first
    try:
        print("🎯 Detecting tone from top 3 ranking articles...")
        tone_analyzer = ToneAnalyzer()
        analyses = []

        top_3 = serp_data.get('organic_results', [])[:3]

        for i, article in enumerate(top_3, 1):
            try:
                print(f"   [Article {i}] Scraping {article.get('title', 'Unknown')}...")

                # Scrape with timeout
                content = await scrape_with_timeout(
                    article['url'],
                    timeout=timeout
                )

                # Analyze
                analysis = await tone_analyzer.analyze_article(content, article['url'])
                analyses.append(analysis)

                print(f"   ✓ Analyzed (formality: {analysis['formality_score']:.0f}, tone: {analysis['tone']})")

            except Exception as e:
                print(f"   ✗ Failed: {str(e)}")
                continue

        # Merge if we got at least 1 analysis
        if analyses:
            tone_profile = merge_tone_analyses(analyses)
            tone_profile['method'] = 'SERP-based'
            print(f"✅ Tone detected: {tone_profile['tone']} (formality: {tone_profile['formality_score']:.0f})")
            return tone_profile
        else:
            print("⚠️  Could not scrape any articles, using fallback...")

    except Exception as e:
        print(f"⚠️  SERP-based tone detection failed: {str(e)}")

    # Fallback to intent-based
    print("🔄 Using intent-based tone detection...")
    tone_profile = IntentBasedToneDetector.get_tone_for_intent(
        keyword_data.get('intent', 'informational')
    )
    tone_profile['method'] = 'Intent-based (fallback)'
    print(f"✅ Tone inferred: {tone_profile['tone']} (formality: {tone_profile['formality_score']:.0f})")

    return tone_profile
```

### Usage in Article Generation

```python
async def generate_article_with_tone(
    keyword_data: dict,
    serp_data: dict,
    ai_provider
):
    """
    Generate article dengan tone profile dari Google ranking
    """

    # Step 1: Get tone profile
    tone_profile = await get_article_tone_profile(keyword_data, serp_data)

    # Step 2: Build generation prompt dengan tone constraints
    prompt = build_article_generation_prompt(
        keyword=keyword_data['keyword'],
        title=keyword_data['title'],
        excerpt=keyword_data.get('excerpt', ''),
        tone=tone_profile['tone'],
        mood=tone_profile['mood'],
        atmosphere=tone_profile['atmosphere'],
        formality_score=tone_profile['formality_score'],
        readability_level=tone_profile['readability_level'],
        style_signals=tone_profile['style_signals'],
        language_style=tone_profile['language_style']
    )

    # Step 3: Generate
    article = await ai_provider.generate(prompt)

    # Step 4: Store tone profile
    article['metadata']['tone_profile'] = tone_profile
    article['metadata']['tone_method'] = tone_profile['method']

    return article
```

---

## 📝 Part 4: Article Generation Prompt Template

```
ARTICLE GENERATION WITH TONE CONTROL

Title: {title}
Keyword: {keyword}

---

TONE & STYLE REQUIREMENTS (from Google top 3 ranking articles):

Tone: {tone}
- Definition: [tone description]
- Examples: [tone examples]

Mood: {mood}
- Convey: [mood description]
- Language: [mood-appropriate words]

Atmosphere: {atmosphere}
- Formality Level: {formality_score}/100
- Language Style: {language_style}

Reading Level: {readability_level}
- Target Audience: [audience description]
- Vocabulary: [vocabulary level]

---

SPECIFIC STYLE GUIDELINES:

Structure:
- Sentence Complexity: {sentence_complexity}
- Paragraph Length: {paragraph_length}
- Use Contractions: {use_contractions}
- Use Personal Pronouns: {use_personal_pronouns}
- Use Exclamation Marks: {use_exclamation_marks}
- Question Frequency: {question_frequency}%

---

CONTENT REQUIREMENTS:

[Your standard E-E-A-T requirements]

---

QUALITY ASSURANCE:

Match tone of top-ranking articles:
{sources}

Do NOT deviate from the tone profile. The tone above is what Google rewards for this keyword.
```

---

## 🔍 Part 5: Quality Assurance

### Tone Consistency Check

```python
class ToneConsistencyChecker:
    """
    Verify artikel matches expected tone profile
    """

    async def check_consistency(
        self,
        generated_article: str,
        expected_tone_profile: dict
    ) -> dict:
        """
        Check if article matches tone profile

        Returns: Pass/Fail dengan detailed feedback
        """

        # Analyze generated article
        analyzer = ToneAnalyzer()
        actual_profile = await analyzer.analyze_article(generated_article, "generated")

        # Compare
        differences = self._compare_profiles(
            expected=expected_tone_profile,
            actual=actual_profile
        )

        # Determine pass/fail
        passed = self._determine_pass_fail(differences)

        return {
            "passed": passed,
            "expected": expected_tone_profile,
            "actual": actual_profile,
            "differences": differences,
            "feedback": self._generate_feedback(differences),
            "confidence": self._calculate_confidence(differences)
        }

    def _compare_profiles(self, expected: dict, actual: dict) -> dict:
        """
        Compare expected vs actual tone profile
        """

        return {
            "tone_match": expected['tone'] == actual['tone'],
            "tone_similarity": 100 - abs(
                self._tone_distance(expected['tone'], actual['tone'])
            ),
            "formality_difference": abs(
                expected['formality_score'] - actual['formality_score']
            ),
            "readability_match": expected['readability_level'] == actual['readability_level'],
            "mood_match": expected['mood'] == actual['mood']
        }

    def _determine_pass_fail(self, differences: dict) -> bool:
        """
        Determine if article passes tone check

        Criteria:
        - Tone must match OR be very similar (>80%)
        - Formality difference must be <15
        - Readability should match
        """

        return (
            (differences['tone_match'] or differences['tone_similarity'] > 80) and
            differences['formality_difference'] < 15 and
            differences['readability_match']
        )

    def _generate_feedback(self, differences: dict) -> str:
        """
        Generate human-readable feedback
        """

        feedback = []

        if not differences['tone_match']:
            feedback.append(f"⚠️  Tone mismatch (similarity: {differences['tone_similarity']:.0f}%)")

        if differences['formality_difference'] > 10:
            feedback.append(f"⚠️  Formality differs by {differences['formality_difference']:.0f} points")

        if not differences['readability_match']:
            feedback.append("⚠️  Readability level doesn't match")

        if not differences['mood_match']:
            feedback.append("⚠️  Mood doesn't match target")

        if not feedback:
            feedback.append("✅ Tone profile matches expected!")

        return " | ".join(feedback)
```

---

## ⚙️ Configuration

```env
# TONE DETECTION
TONE_DETECTION_METHOD=serp  # serp or intent
TONE_DETECTION_SCRAPE_TIMEOUT=30  # seconds
TONE_SCRAPE_RETRY_COUNT=3
FALLBACK_TO_INTENT=true

# TONE GENERATION
TONE_CONSISTENCY_WEIGHT=0.9  # How strictly to match
TONE_PROFILE_CACHE=true
CACHE_TTL=86400  # 24 hours

# QUALITY CHECKS
TONE_CONSISTENCY_CHECK=true
TONE_PASS_THRESHOLD=0.85  # 85% confidence
AUTO_REGENERATE_ON_FAIL=true
```

---

## 📊 Success Metrics

Track ini untuk setiap artikel:

```
✅ Tone detection success rate: 95%+
✅ Tone detection method: SERP-based (90%+), Fallback (10%-)
✅ Tone consistency pass rate: 90%+
✅ Average scraping time: <10 sec per article
✅ Formality difference: <10 points
✅ Readability match: 85%+
```

---

## 🚨 Error Handling

| Issue | Cause | Solution |
|-------|-------|----------|
| Cannot scrape article | Connection timeout | Use fallback (intent-based) |
| Scraping takes too long | Slow website | Increase timeout or skip |
| Tone profile too generic | No data from SERP | Use intent-based instead |
| Formality mismatch | AI ignored constraints | Regenerate with stricter prompt |
| Inconsistent tone | Random AI behavior | Add example articles to prompt |

---

## 🔄 Complete Integration Flow

```
Keyword + SERP Data
    ↓
Detect Tone (SERP-based preferred)
    ↓
Generate Article (with tone constraints)
    ↓
Check Tone Consistency
    ↓
Pass? → Continue
Fail? → Regenerate or Manual Review
    ↓
Generate Featured Image (same tone)
    ↓
Upload to WordPress
    ↓
✅ Published
```

---

*Production-Ready Tone Detection System*
*Based on actual Google ranking articles*
