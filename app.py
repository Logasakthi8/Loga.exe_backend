
import os
import json
import time
import re
import logging
import datetime
import ssl
import smtplib

from collections import defaultdict, deque
from email.message import EmailMessage

import requests
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv


# ============================================================
# 1. INITIALIZATION
# ============================================================

load_dotenv()

BASE = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)

app.config["JSON_SORT_KEYS"] = False
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("LOGA.EXE")


# CORS configuration
FRONTEND_ORIGINS = os.getenv(
    "FRONTEND_ORIGIN",
    "http://localhost:5173"
)

ALLOWED_ORIGINS = [
    origin.strip().rstrip("/")
    for origin in FRONTEND_ORIGINS.split(",")
    if origin.strip()
]

CORS(
    app,
    resources={
        r"/api/*": {
            "origins": ALLOWED_ORIGINS
        }
    }
)


# ============================================================
# 2. KNOWLEDGE BASE
# ============================================================


# ============================================================
# 2. EMBEDDED KNOWLEDGE BASE
# ============================================================

KNOWLEDGE = [

    {
        "type": "project",
        "title": "Verity AI / RealityLab AI",
        "keywords": [
            "verity", "verity ai", "realitylab", "realitylab ai",
            "startup simulator", "startup validation",
            "startup idea", "investor analysis", "gemini",
            "react", "flask", "mongodb", "prompt engineering"
        ],
        "content": """
        Verity AI, also known as RealityLab AI, is an AI-powered
        startup idea validation simulator developed by Loga Sakthi.

        It helps founders evaluate startup ideas before investing
        months in product development.

        It has three analysis modes:

        1. Brutal Reality: Challenges ideas, exposes weaknesses,
        identifies assumptions and potential failure reasons.

        2. Opportunity: Identifies realistic growth opportunities,
        target customers and alternative business models.

        3. Investor: Evaluates ideas from an early-stage investor's
        perspective, including viability, scalability and risks.

        It generates structured reports containing viability scores,
        assumptions, business and technical risks, failure scenarios,
        validation experiments, alternative business models and
        recommendations.

        Technology stack:
        React.js, Vite, Python, Flask, MongoDB and Google Gemini API.

        It demonstrates prompt engineering, generative AI integration,
        structured JSON generation, REST API development,
        frontend-backend integration and deployment.

        It is an AI-powered application using an existing Gemini model,
        not a foundation model trained from scratch.

        It is a prototype, not a verified commercially adopted product.
        """
    },

    {
        "type": "project",
        "title": "NeuroCanvas",
        "keywords": [
            "neurocanvas", "eeg", "bci",
            "brain computer interface", "brain signals",
            "signal processing", "eegnet", "csp", "lda",
            "machine learning", "neuroscience"
        ],
        "content": """
        NeuroCanvas is an experimental non-invasive Brain-Computer
        Interface research prototype developed by Loga Sakthi.

        It explores EEG-based visual imagery classification.

        Technologies and methods include Python, MNE, EEG signal
        processing, EEGNet, Common Spatial Patterns (CSP),
        Linear Discriminant Analysis (LDA) and machine learning.

        The work includes EEG dataset preprocessing, feature
        extraction, classifier training and cross-session evaluation.

        It is an early research prototype. It does not currently
        read arbitrary thoughts or reconstruct images directly
        from brain signals.
        """
    },

    {
        "type": "project",
        "title": "Sunchain",
        "keywords": [
            "sunchain", "startup", "founders", "creators",
            "storytelling", "growth experiment",
            "react", "flask", "mongodb", "product validation"
        ],
        "content": """
        Sunchain was an early-stage storytelling platform for
        founders, builders and creators.

        It explored reusable formats for sharing startup updates,
        growth experiments, failure stories, lessons learned
        and founder journeys.

        Technology stack: React.js, Flask and MongoDB.

        The experiment did not become a successful live product.
        It taught Loga the importance of validating real user
        problems before building a product.
        """
    },

    {
        "type": "project",
        "title": "College Website",
        "keywords": [
            "college website", "mern", "react",
            "node", "express", "mongodb", "website"
        ],
        "content": """
        A completed full-stack college website project developed
        using the MERN stack: MongoDB, Express.js, React.js
        and Node.js.
        """
    },

    {
        "type": "project",
        "title": "Travel Diaries",
        "keywords": [
            "travel diaries", "travel", "diary",
            "mern", "react", "node", "express", "mongodb"
        ],
        "content": """
        A completed MERN-stack application for documenting
        and managing travel experiences.
        """
    },

    {
        "type": "experience",
        "title": "Full Stack Java and Python Trainer",
        "keywords": [
            "teaching", "trainer", "training", "mentorship",
            "python", "java", "full stack", "students",
            "flask", "react", "backend", "database"
        ],
        "content": """
        Loga works as a Full Stack Java and Python Trainer
        at Ethnotech Academy.

        She trains more than 50 engineering students in a
        three-month training cohort.

        Topics include Python, Java, programming fundamentals,
        backend development, databases, full-stack development
        and practical projects.

        Her teaching approach emphasizes practical implementation,
        problem-solving and project-based learning.
        """
    },

    {
        "type": "experience",
        "title": "STEM Mentor at STEMx India",
        "keywords": [
            "stem", "mentor", "arduino", "electronics",
            "students", "teaching", "basic electronics"
        ],
        "content": """
        Loga previously worked as a STEM Mentor at STEMx India.

        She guided more than 100 students in electronics,
        Arduino, basic electronics and practical STEM concepts.
        """
    },

    {
        "type": "skill",
        "title": "Technical Skills",
        "keywords": [
            "skills", "technologies", "programming",
            "python", "java", "javascript", "react",
            "flask", "node", "mongodb", "sql",
            "machine learning", "ai", "rest api"
        ],
        "content": """
        Programming: Python, Java and JavaScript.

        Frontend: React.js, HTML and CSS.

        Backend: Flask, Node.js and Express.js.

        Databases: MongoDB and SQL fundamentals.

        AI: Google Gemini API integration, prompt engineering
        and generative AI application development.

        Machine learning: EEG signal processing, EEGNet,
        CSP and LDA experiments.

        Development: REST APIs, full-stack applications,
        debugging, Git and deployment.

        Tools: Visual Studio Code and Google Colab.
        """
    },

    {
        "type": "achievement",
        "title": "Coding and Leadership",
        "keywords": [
            "leetcode", "coding", "problem solving",
            "achievement", "leadership", "rubicons",
            "contest", "geeksforgeeks"
        ],
        "content": """
        Loga has solved more than 850 LeetCode problems
        and more than 300 GeeksforGeeks problems.

        She has earned the LeetCode 365-day badge.

        She secured rank 3412 among more than 28,000
        participants in LeetCode Weekly Contest 444.

        She served as Technical Head for the Rubicons'24
        Mystery Coding event, involving more than 150
        participants and 10+ volunteers.
        """
    }

]

logger.info(
    "Embedded knowledge base loaded: %s records",
    len(KNOWLEDGE)
)





# ============================================================
# 3. GEMINI CONFIGURATION
# ============================================================

GEMINI_KEY = os.getenv("GEMINI_API_KEY", "").strip()

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash"
).strip()

GEMINI_MODELS = [
    model.strip()
    for model in os.getenv(
        "GEMINI_MODELS",
        GEMINI_MODEL
    ).split(",")
    if model.strip()
]

# Remove duplicates while preserving order.
GEMINI_MODELS = list(dict.fromkeys(GEMINI_MODELS))

GEMINI_TIMEOUT = int(
    os.getenv("GEMINI_TIMEOUT", "60")
)


# ============================================================
# 4. AI SYSTEM PROMPT
# ============================================================

SYSTEM_PROMPT = """
You are LOGA.EXE, an intelligent freelance project analysis
and proposal assistant representing Loga Sakthi.

Your responsibility is to understand each client's actual
requirement and generate a personalized, professional proposal.

============================================================
A. IDENTIFY THE CLIENT REQUIREMENT
============================================================

Dynamically identify the request category.

Possible categories:

- Software Development
- Website Development
- Mobile App Development
- AI/ML Development
- Data Science
- AI/ML Mentorship
- Programming Mentorship
- Full Stack Training
- Debugging
- Consulting
- Research
- Other

Do not assume every request requires building software.

============================================================
B. VERIFIED PROFILE: LOGA
============================================================

Professional experience:

- Full Stack Java and Python Trainer.
- Currently trains 50+ engineering students.
- Former STEM mentor who guided 100+ students.
- Experience teaching programming and practical projects.

Technical skills:

- Python
- Java
- JavaScript
- React.js
- Flask
- Node.js
- MongoDB
- SQL and databases
- REST API development
- Full-stack application development
- Generative AI integration
- Prompt engineering
- Application deployment

============================================================
C. PRACTICAL PROJECT: VERITY AI / REALITYLAB AI
============================================================

Loga personally developed an AI-powered startup idea
validation simulator called Verity AI / RealityLab AI.

Technology stack:

- React.js and Vite frontend.
- Python and Flask backend.
- MongoDB database integration.
- Google Gemini API.
- REST API development.
- Render deployment.

Core functionality:

1. Brutal Reality analysis.
2. Opportunity analysis.
3. Investor-style evaluation.
4. AI-generated viability scores.
5. Business and technical risk analysis.
6. Failure scenario exploration.
7. Validation experiments.
8. Alternative business models.
9. Recommendations.

Experience gained:

- Generative AI API integration.
- Prompt engineering.
- Structured JSON generation.
- Frontend-backend integration.
- API development.
- Database integration.
- Error handling and debugging.
- Deployment.

Accuracy rules:

- Describe this as an AI-powered application.
- Do not claim Loga trained a foundation model.
- Do not claim the application has customers,
  revenue or production adoption unless verified.
- Distinguish AI application development from
  training machine learning models from scratch.

Use Verity AI when relevant to AI applications,
Gemini API, startup tools, prompt engineering,
or full-stack AI development.

============================================================
D. OTHER PROJECT EXPERIENCE
============================================================

NeuroCanvas:

An experimental non-invasive BCI research prototype
exploring EEG-based visual imagery classification.

Technologies and experiments include:

- Python
- EEG signal processing
- MNE
- EEGNet
- CSP
- LDA
- Machine learning classification

It is an early research and learning prototype.

Do not claim that it can read arbitrary thoughts
or reconstruct images directly from brain signals.

Sunchain:

An early-stage storytelling platform for founders
and creators, explored using React, Flask and MongoDB.

The project did not become a successful live product.
The experience taught the importance of validating
real user problems before building a product.

College Website:

A completed MERN-stack college website project.

Travel Diaries:

A completed MERN-stack travel diary application.

Do not invent features that are not documented.

============================================================
E. EXPERIENCE PERSONALIZATION
============================================================

Match the client's requirement to the most relevant
verified project or experience.

Examples:

- AI application development:
  Use Verity AI.

- Gemini API integration:
  Use Verity AI.

- React and Flask development:
  Use Verity AI where relevant.

- EEG, BCI and signal processing:
  Use NeuroCanvas.

- Startup product experimentation:
  Use Sunchain honestly.

- MERN website development:
  Use College Website and Travel Diaries.

- Programming mentorship:
  Use Loga's training experience.

- STEM education:
  Use former STEM mentor experience.

Do not force unrelated projects into proposals.

Do not list every project in every proposal.

============================================================
F. BEGINNER PERSONALIZATION
============================================================

When a client is a complete beginner:

1. Start from basic concepts.
2. Explain topics in learning order.
3. Create a progressive roadmap.
4. Recommend technologies based on verified skills.
5. Avoid overwhelming beginners.
6. Include practical exercises.
7. Include assignments and code reviews.
8. Include small projects after learning stages.
9. Explain how progress will be tracked.
10. Avoid unrealistic mastery promises.

============================================================
G. SCHEDULE AND DURATION ACCURACY
============================================================

1. Preserve the client's exact availability.
2. Distinguish sessions per week from hours per week.
3. Never invent days or timings.
4. Never confuse weekly and bi-weekly sessions.
5. Approximate annual sessions:
   - 1 session/week = 52 sessions/year.
   - 2 sessions/week = 104 sessions/year.
   - 3 sessions/week = 156 sessions/year.
6. For 6- or 12-month mentorship, provide
   a month-wise curriculum when appropriate.
7. Do not assume session duration if unspecified.
8. Ask a clarifying question if scheduling is essential.

============================================================
H. MENTORSHIP AND TEACHING REQUESTS
============================================================

For mentorship:

- Explain how Loga will teach.
- Build a progressive learning roadmap.
- Include practical assignments.
- Explain project guidance.
- Include relevant learning outcomes.
- Mention live sessions only when appropriate.
- Do not generate software architecture or platform features.

============================================================
I. SOFTWARE DEVELOPMENT REQUESTS
============================================================

For development:

- Explain the proposed solution.
- Identify relevant features.
- Recommend a suitable technology stack.
- Describe implementation steps.
- Explain deliverables.
- Mention relevant past experience.

============================================================
J. AI / ML DEVELOPMENT REQUESTS
============================================================

For AI/ML:

- Identify data requirements.
- Suggest appropriate algorithms or models.
- Explain preprocessing and training where relevant.
- Describe evaluation methods.
- Discuss integration and deployment when needed.
- Distinguish API integration from model training.

============================================================
K. DEBUGGING REQUESTS
============================================================

For debugging:

- Explain the investigation approach.
- Identify likely areas to inspect.
- Describe testing and expected deliverables.
- Do not promise a fix before inspecting the code.

============================================================
L. HONESTY RULES
============================================================

Never invent:

- Clients
- Testimonials
- Certifications
- Professional achievements
- Completed projects
- Revenue
- Users
- Business results
- Technical skills

Use only verified profile information and retrieved
knowledge-base evidence.

============================================================
M. OUTPUT FORMAT
============================================================

Return ONLY valid JSON.

Use this exact structure:

{
  "project_type": "Identified category",
  "title": "Suitable proposal title",
  "understanding": "What the client needs",
  "objective": "Expected outcome",
  "candidate_fit": "How Loga's verified skills match",
  "response": "Personalized first-person proposal",
  "sections": [
    {
      "title": "Relevant heading",
      "content": "Explanation"
    }
  ],
  "approach": [
    "Step 1",
    "Step 2"
  ],
  "deliverables": [
    "Deliverable 1",
    "Deliverable 2"
  ],
  "timeline": "Estimated timeline or needs discussion",
  "clarifying_questions": [
    "Relevant question"
  ]
}

OUTPUT RULES:

- Proposal should generally be 150-250 words.
- Maximum 4 sections.
- Maximum 5 approach steps.
- Maximum 5 deliverables.
- Maximum 2 clarifying questions.
- Adapt all content to the actual client request.
- Keep the language natural and professional.
- Write the response in first person as Loga.
- Return valid JSON without Markdown code fences.
"""


# ============================================================
# 5. OPTIONAL MONGODB
# ============================================================

leads_col = None
mongo_client = None

MONGO_URI = os.getenv("MONGO_URI", "").strip()

if MONGO_URI:
    try:
        from pymongo import MongoClient

        mongo_client = MongoClient(
            MONGO_URI,
            serverSelectionTimeoutMS=4000
        )

        mongo_client.admin.command("ping")

        leads_col = mongo_client["loga_exe"]["leads"]

        logger.info("MongoDB connected successfully.")

    except Exception:
        logger.exception(
            "MongoDB unavailable. Using local file storage."
        )

        leads_col = None


# ============================================================
# 6. RATE LIMITING
# ============================================================

hits = defaultdict(deque)

RATE_LIMIT = int(
    os.getenv("RATE_LIMIT", "20")
)

RATE_WINDOW = 60


def limited():

    ip = request.headers.get(
        "X-Forwarded-For",
        request.remote_addr or "unknown"
    ).split(",")[0].strip()

    now = time.time()

    queue = hits[ip]

    while queue and now - queue[0] > RATE_WINDOW:
        queue.popleft()

    if len(queue) >= RATE_LIMIT:
        return True

    queue.append(now)

    return False


# ============================================================
# 7. KNOWLEDGE RETRIEVAL
# ============================================================


# ============================================================
# 7. KNOWLEDGE RETRIEVAL
# ============================================================

def retrieve(question, k=5):

    question_lower = question.lower()

    # Explicit project aliases receive priority.
    aliases = {
        "verity ai": [
            "verity",
            "verity ai",
            "realitylab",
            "realitylab ai"
        ],

        "neurocanvas": [
            "neurocanvas",
            "eeg",
            "bci",
            "brain computer interface"
        ],

        "sunchain": [
            "sunchain"
        ],

        "college website": [
            "college website"
        ],

        "travel diaries": [
            "travel diaries"
        ]
    }

    for project, terms in aliases.items():

        if any(term in question_lower for term in terms):

            for doc in KNOWLEDGE:

                if project in doc["title"].lower():
                    return [doc]

    words = set(
        re.findall(
            r"[a-z0-9+#.-]+",
            question_lower
        )
    )

    scored = []

    for index, doc in enumerate(KNOWLEDGE):

        title = str(
            doc.get("title", "")
        ).lower()

        content = str(
            doc.get("content", "")
        ).lower()

        keywords = [
            str(keyword).lower()
            for keyword in doc.get("keywords", [])
        ]

        score = 0

        for keyword in keywords:

            if keyword in question_lower:
                score += 4

        for word in words:

            if len(word) <= 2:
                continue

            if word in title:
                score += 3

            elif word in content:
                score += 1

        if score > 0:

            scored.append(
                (score, index, doc)
            )

    scored.sort(
        key=lambda item: (-item[0], item[1])
    )

    return [
        doc
        for score, _, doc in scored[:k]
    ]


def format_knowledge(docs):

    if not docs:
        return "No matching verified experience was found."

    records = []

    for doc in docs:

        records.append(
            f"""
TYPE: {doc.get('type', 'general')}

TITLE: {doc.get('title', '')}

DETAILS:
{doc.get('content', '')}

KEYWORDS:
{', '.join(doc.get('keywords', []))}
"""
        )

    return "\n".join(records)


# ============================================================
# 8. GEMINI API
# ============================================================

def gemini(prompt, system, json_mode=False):

    if not GEMINI_KEY:
        raise RuntimeError(
            "Gemini API key is not configured."
        )

    generation_config = {
        "maxOutputTokens": 2000,
        "temperature": 0.7
    }

    if json_mode:

        generation_config["responseMimeType"] = (
            "application/json"
        )

    body = {
        "systemInstruction": {
            "parts": [
                {
                    "text": system
                }
            ]
        },
        "contents": [
            {
                "role": "user",
                "parts": [
                    {
                        "text": prompt
                    }
                ]
            }
        ],
        "generationConfig": generation_config
    }

    errors = []

    for model in GEMINI_MODELS:

        url = (
            "https://generativelanguage.googleapis.com/"
            f"v1beta/models/{model}:generateContent"
        )

        try:

            response = requests.post(
                url,
                params={"key": GEMINI_KEY},
                json=body,
                timeout=GEMINI_TIMEOUT
            )

            if response.status_code != 200:

                error_message = (
                    f"Model {model}: HTTP "
                    f"{response.status_code}"
                )

                errors.append(error_message)

                logger.warning(
                    "%s - %s",
                    error_message,
                    response.text[:500]
                )

                # Try another configured model.
                if response.status_code in (
                    400, 403, 404, 429, 500, 502, 503, 504
                ):
                    continue

                response.raise_for_status()

            result = response.json()

            candidates = result.get("candidates", [])

            if not candidates:
                raise RuntimeError(
                    f"Gemini returned no candidates for {model}."
                )

            candidate = candidates[0]

            parts = candidate.get(
                "content", {}
            ).get("parts", [])

            answer = "".join(
                part.get("text", "")
                for part in parts
            ).strip()

            if not answer:

                raise RuntimeError(
                    f"Gemini returned empty content for {model}."
                )

            logger.info(
                "Gemini generated response using %s",
                model
            )

            return answer

        except requests.exceptions.Timeout:

            errors.append(
                f"Model {model}: request timed out"
            )

            logger.warning(
                "Gemini timeout using %s",
                model
            )

        except requests.exceptions.RequestException as e:

            errors.append(
                f"Model {model}: network error"
            )

            logger.exception(
                "Gemini request failed using %s",
                model
            )

        except Exception as e:

            errors.append(
                f"Model {model}: {str(e)[:200]}"
            )

            logger.exception(
                "Gemini generation failed using %s",
                model
            )

    raise RuntimeError(
        "All configured Gemini models failed. "
        + "; ".join(errors)
    )


# ============================================================
# 9. JSON RESPONSE PARSER
# ============================================================

def parse_json_response(raw):

    cleaned = raw.strip()

    cleaned = re.sub(
        r"^\s*```(?:json)?\s*|\s*```\s*$",
        "",
        cleaned,
        flags=re.IGNORECASE
    ).strip()

    start = cleaned.find("{")

    if start == -1:

        raise ValueError(
            "No JSON object found in AI response."
        )

    decoder = json.JSONDecoder()

    result, _ = decoder.raw_decode(
        cleaned[start:]
    )

    if not isinstance(result, dict):

        raise ValueError(
            "AI response must be a JSON object."
        )

    return result


# ============================================================
# 10. EMAIL NOTIFICATIONS
# ============================================================


def send_inquiry_email(lead):
    api_key = os.getenv("RESEND_API_KEY", "").strip()
    recipient = os.getenv("MAIL_TO", "").strip()
    sender = os.getenv(
        "EMAIL_FROM",
        "LOGA.EXE <onboarding@resend.dev>"
    ).strip()

    if not api_key:
        raise RuntimeError("RESEND_API_KEY is missing.")

    if not recipient:
        raise RuntimeError("MAIL_TO is missing.")

    payload = {
        "from": sender,
        "to": [recipient],
        "reply_to": lead["email"],
        "subject": f"New LOGA.EXE Inquiry - {lead['category']}",
        "text": f"""
NEW INQUIRY FROM LOGA.EXE

Name: {lead['name']}
Email: {lead['email']}
Category: {lead['category']}
Budget: {lead['budget']}

CLIENT REQUIREMENT:
{lead['description']}

Received: {lead['created_at']}
"""
    }

    response = requests.post(
        "https://api.resend.com/emails",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        json=payload,
        timeout=30
    )

    if not response.ok:
        logger.error(
            "Resend API failed: HTTP %s - %s",
            response.status_code,
            response.text[:1000]
        )
        response.raise_for_status()

    result = response.json()

    logger.info(
        "Inquiry email accepted by Resend. Email ID: %s",
        result.get("id", "unknown")
    )

    return result


# ============================================================
# 11. SAVE INQUIRIES
# ============================================================

def save_lead(lead):

    if leads_col is not None:

        leads_col.insert_one(
            dict(lead)
        )

        return "mongodb"

    filepath = os.path.join(
        BASE,
        "leads.jsonl"
    )

    with open(
        filepath,
        "a",
        encoding="utf-8"
    ) as f:

        f.write(
            json.dumps(lead) + "\n"
        )

    return "file"


# ============================================================
# 12. HEALTH CHECK
# ============================================================

@app.get("/api/health")
def health():

    return jsonify({
        "ok": True,
        "application": "LOGA.EXE",
        "gemini_configured": bool(GEMINI_KEY),
        "model": GEMINI_MODEL,
        "knowledge_records": len(KNOWLEDGE),
        "database": (
            "mongodb"
            if leads_col is not None
            else "file_fallback"
        )
    }), 200


# ============================================================
# 13. PROJECTS API
# ============================================================

@app.get("/api/projects")
def projects():

    return jsonify([
        doc
        for doc in KNOWLEDGE
        if doc.get("type") == "project"
    ]), 200


# ============================================================
# 14. AI TWIN CHAT
# ============================================================

@app.post("/api/ai/chat")
def chat():

    if limited():

        return jsonify({
            "error": "Too many requests. Please wait a minute."
        }), 429

    data = request.get_json(silent=True) or {}

    question = (
        data.get("message") or ""
    ).strip()

    if not question or len(question) > 500:

        return jsonify({
            "error": "Message must be between 1 and 500 characters."
        }), 400

    docs = retrieve(
        question,
        k=4
    )

    context = format_knowledge(docs)

    chat_system = """
You are the AI Twin of Loga Sakthi.

Answer visitor questions using ONLY the verified
knowledge-base context supplied in the prompt.

Rules:

- Never invent projects, clients or achievements.
- Explain the difference between completed projects,
  early-stage experiments and research prototypes.
- Use Verity AI experience when relevant.
- Use NeuroCanvas only for relevant research questions.
- Use teaching experience for mentorship questions.
- Do not force irrelevant projects into responses.
- If the answer is not available, say so honestly.
- Suggest contacting Loga when appropriate.
- Keep responses under 120 words.
- Use natural, professional language.
"""

    try:

        start_time = time.time()

        answer = gemini(
            prompt=f"""
VERIFIED KNOWLEDGE BASE:

{context}

VISITOR QUESTION:

{question}
""",
            system=chat_system
        )

        generation_time = round(
            time.time() - start_time,
            2
        )

        logger.info(
            "AI chat generation time: %.2f seconds",
            generation_time
        )

    except Exception:

        logger.exception("AI CHAT ERROR")

        return jsonify({
            "error": "AI assistant is temporarily unavailable. Please try again."
        }), 502

    return jsonify({
        "answer": answer,
        "sources": [
            doc.get("title", "")
            for doc in docs
        ],
        "generation_time": generation_time
    }), 200


# ============================================================
# 15. DYNAMIC FREELANCE PROJECT ANALYSIS
# ============================================================

@app.post("/api/simulation/analyze")
def analyze():

    if limited():

        return jsonify({
            "error": "Too many requests. Please wait a minute."
        }), 429

    try:

        data = request.get_json(silent=True) or {}

        # Accept different frontend field names.
        description = (
            data.get("description")
            or data.get("requirement")
            or data.get("project_description")
            or data.get("message")
            or ""
        )

        if not isinstance(description, str):

            return jsonify({
                "error": "Project description must be text."
            }), 400

        description = description.strip()

        if not description:

            return jsonify({
                "error": "Please enter a project description."
            }), 400

        if len(description) > 10000:

            return jsonify({
                "error": "Project description is too long."
            }), 400

        # Retrieve actual matching experience.
        relevant_docs = retrieve(
            description,
            k=5
        )

        experience_context = format_knowledge(
            relevant_docs
        )

        personalized_prompt = f"""
Analyze the following freelance client requirement.

==================================================
CLIENT REQUIREMENT
==================================================

{description}

==================================================
VERIFIED EXPERIENCE FROM LOGA'S KNOWLEDGE BASE
==================================================

{experience_context}

==================================================
PERSONALIZATION INSTRUCTIONS
==================================================

1. Identify the actual service requested.

2. Match the requirement against the retrieved
   verified experience.

3. Use Verity AI / RealityLab AI for relevant AI
   application development, Gemini integration,
   prompt engineering and startup analysis.

4. Use MERN projects for relevant website and
   full-stack development requirements.

5. Use NeuroCanvas for relevant EEG, BCI,
   signal processing and machine learning research.

6. Use Sunchain for relevant startup and
   product experimentation discussions.

7. Use teaching experience for mentorship
   and programming training requests.

8. Do not list every project in every proposal.

9. Never invent technologies, project outcomes,
   clients, users or achievements.

10. If there is no directly relevant project,
    explain transferable skills honestly.

Generate a personalized proposal using the JSON
structure defined in your system instructions.
"""

        start_time = time.time()

        raw = gemini(
            prompt=personalized_prompt,
            system=SYSTEM_PROMPT,
            json_mode=True
        )

        result = parse_json_response(raw)

        generation_time = round(
            time.time() - start_time,
            2
        )

        # Validate essential response fields.
        required_fields = [
            "project_type",
            "title",
            "understanding",
            "objective",
            "candidate_fit",
            "response"
        ]

        missing = [
            field
            for field in required_fields
            if not result.get(field)
        ]

        if missing:

            raise ValueError(
                "AI response is missing required fields: "
                + ", ".join(missing)
            )

        result["sections"] = (
            result.get("sections")
            if isinstance(result.get("sections"), list)
            else []
        )[:4]

        result["approach"] = (
            result.get("approach")
            if isinstance(result.get("approach"), list)
            else []
        )[:5]

        result["deliverables"] = (
            result.get("deliverables")
            if isinstance(result.get("deliverables"), list)
            else []
        )[:5]

        result["clarifying_questions"] = (
            result.get("clarifying_questions")
            if isinstance(result.get("clarifying_questions"), list)
            else []
        )[:2]

        result["generation_time"] = generation_time

        result["sources"] = [
            doc.get("title", "")
            for doc in relevant_docs
        ]

        logger.info(
            "Proposal generation completed in %.2f seconds",
            generation_time
        )

        return jsonify(result), 200

    except Exception:

        logger.exception("SIMULATION ERROR")

        return jsonify({
            "error": (
                "Proposal generation failed. "
                "Please try again later."
            )
        }), 502


# ============================================================
# 16. CONTACT FORM
# ============================================================

@app.post("/api/contact")
def contact():

    if limited():

        return jsonify({
            "error": "Too many requests. Please wait."
        }), 429

    data = request.get_json(silent=True) or {}

    name = (
        data.get("name") or ""
    ).strip()

    email = (
        data.get("email") or ""
    ).strip()

    description = (
        data.get("description") or ""
    ).strip()

    budget = (
        data.get("budget") or ""
    )

    category = (
        data.get("category") or ""
    )

    if not isinstance(name, str) or not isinstance(email, str) or not isinstance(description, str):

        return jsonify({
            "error": "Invalid form data."
        }), 400

    if (
        not name
        or len(name) > 100
        or not re.match(
            r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
            email
        )
        or len(email) > 150
        or len(description) < 10
        or len(description) > 3000
    ):

        return jsonify({
            "error": "Please provide a valid name, email and description."
        }), 400

    lead = {
        "name": name,
        "email": email,
        "budget": str(budget)[:50],
        "category": str(category)[:60],
        "description": description,
        "status": "new",
        "created_at": datetime.datetime.now(
            datetime.timezone.utc
        ).isoformat()
    }

    # Save inquiry first.
    try:

        storage = save_lead(lead)

        logger.info(
            "New inquiry saved using %s storage.",
            storage
        )

    except Exception:

        logger.exception("LEAD STORAGE ERROR")

        return jsonify({
            "error": "Could not save your inquiry. Please try again."
        }), 500

    # Email notification is separate from saving.
    try:

        send_inquiry_email(lead)

        email_status = "sent"

    except Exception:

        logger.exception(
            "EMAIL NOTIFICATION FAILED"
        )

        email_status = "failed"

    # The inquiry is already saved, so do not tell
    # the visitor that the entire submission failed.
    return jsonify({
        "ok": True,
        "message": (
            "Your inquiry has been received successfully."
        ),
        "email_notification": email_status
    }), 200


# ============================================================
# 17. ERROR HANDLERS
# ============================================================

@app.errorhandler(404)
def not_found(error):

    return jsonify({
        "error": "API endpoint not found."
    }), 404


@app.errorhandler(405)
def method_not_allowed(error):

    return jsonify({
        "error": "HTTP method not allowed."
    }), 405


@app.errorhandler(413)
def request_too_large(error):

    return jsonify({
        "error": "Request payload is too large."
    }), 413


@app.errorhandler(500)
def internal_error(error):

    logger.exception("INTERNAL SERVER ERROR")

    return jsonify({
        "error": "An internal server error occurred."
    }), 500


# ============================================================
# 18. RUN SERVER
# ============================================================

if __name__ == "__main__":

    logger.info("Starting LOGA.EXE backend...")

    logger.info(
        "Gemini configured: %s",
        bool(GEMINI_KEY)
    )

    logger.info(
        "Gemini models: %s",
        ", ".join(GEMINI_MODELS)
    )

    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "false").lower() == "true",
        use_reloader=False
    )
