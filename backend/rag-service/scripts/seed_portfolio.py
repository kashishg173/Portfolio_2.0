"""
One-off seed script for the Projects and Project Explorer / Ask Kashish
knowledge base. Run with:

    cd backend/rag-service
    source .venv/bin/activate
    RAG_SERVICE_URL=http://localhost:8001 python -m scripts.seed_portfolio

Talks to rag-service over HTTP rather than opening its own DB session —
rag-service is the sole owner of the database, including for tooling like
this (see docs/build-plan.md). Defaults to http://localhost:8001, correct
when rag-service is running via Docker Compose with the usual port mapping;
override RAG_SERVICE_URL if it's running elsewhere.

Safe to re-run: the API upserts by `slug` (projects) / `title` (documents)
rather than blindly inserting duplicates.
"""

import os

import httpx

RAG_SERVICE_URL = os.environ.get("RAG_SERVICE_URL", "http://localhost:8001")
# Must match rag-service's INTERNAL_API_TOKEN (compose default for local dev).
AUTH_HEADERS = {"X-Internal-Token": os.environ.get("INTERNAL_API_TOKEN", "dev-internal-token")}
# Against the deployed (IAM-protected) rag-service, also send your Google
# identity: export ID_TOKEN=$(gcloud auth print-identity-token)
if os.environ.get("ID_TOKEN"):
    AUTH_HEADERS["Authorization"] = f"Bearer {os.environ['ID_TOKEN']}"

PROJECTS = [
    {
        "slug": "portfolio-website",
        "name": "Personal Portfolio with RAG Assistant",
        "summary": (
            "A Vue 3 + Pinia front end on Firebase and three FastAPI "
            "microservices on Cloud Run that scale independently (public API, RAG service on "
            "PostgreSQL + pgvector, LLM worker on Gemini). The chat assistant answers only from a "
            "29-document verified knowledge base."
        ),
        "architecture_notes": (
            "Wrote a 53-question eval set covering answers, retrieval, prompt injection and "
            "off-topic requests. Current results: 50/53 end to end, 25/25 Q&A, 9/9 injection attempts "
            "refused and 97% top-5 retrieval accuracy. Used it to tune a similarity threshold that "
            "turns away off-topic questions before they reach the LLM.\n\n"
            "Repeat questions are answered from a Redis cache, cutting latency from about 9 s to 3 ms. "
            "Per-visitor rate limits (3/min, 10/day) and a 30-call daily LLM cap keep running costs "
            "inside free tiers.\n\n"
            "Secured with fail-closed authentication, per-service least-privilege IAM and CSP headers. "
            "PostgreSQL (SQL) schema with Alembic migrations; GitHub Actions CI on every push and pull "
            "request."
        ),
        "tradeoffs": None,
        "tech_stack": ["Python", "FastAPI", "Vue 3", "PostgreSQL", "pgvector", "Redis", "GCP"],
        "github_url": "https://github.com/kashishg173/Portfolio_2.0",
        "demo_url": None,
        "is_featured": True,
        "display_order": 0,
    },
    {
        "slug": "lms-ai",
        "name": "LMS AI: Multi-Tenant AI CRM Platform",
        "summary": (
            "A multi-tenant AI-enabled CRM platform supporting 3 user roles, secure authentication, "
            "and tenant-isolated access to business data."
        ),
        "architecture_notes": (
            "Next.js/React frontend talking to a FastAPI backend (49 REST endpoints total, 8 "
            "AI-specific), with MongoDB for both business data and embedding storage via PyMongo. "
            "Includes an AI-powered RAG Q&A system using OpenAI LLMs and the text-embedding-3-small "
            "model to retrieve relevant information from lead documents, profiles, and comments via "
            "top-5 cosine-similarity search, with semantic query caching and tenant-scoped retrieval. "
            "Also includes an AI Email Composer that generates personalized sales content using CRM "
            "context, configurable generation parameters, and dynamic placeholder mapping."
        ),
        "tradeoffs": None,
        "tech_stack": ["Python", "FastAPI", "Next.js", "React", "MongoDB", "OpenAI", "PyMongo", "NumPy", "Pydantic"],
        "github_url": "https://github.com/SaturnAI/LMS-AI-Frontend",
        "demo_url": "https://lmsai.saturnai.in/",
        "is_featured": True,
        "display_order": 1,
    },
    {
        "slug": "hand-distance-game",
        "name": "Game with Hand Distance Measurement",
        "summary": (
            "An interactive hand gesture-based game using real-time image processing and hand "
            "tracking, with a dynamic scoring system."
        ),
        "architecture_notes": (
            "Built with OpenCV 4.5 for real-time image processing and MediaPipe Hands for hand "
            "tracking, using cvzone, NumPy, and Matplotlib. The HandDetector module is configured with "
            "a detection confidence threshold of 0.8 and a maximum of 1 tracked hand. Scoring uses a "
            "2-second reaction time window and tracks the maximum score achieved, starting from 0."
        ),
        "tradeoffs": None,
        "tech_stack": ["Python", "OpenCV", "MediaPipe", "cvzone", "NumPy", "Matplotlib"],
        "github_url": "https://github.com/kashishg173/Game-with-Hand-distance-measurement",
        "demo_url": "https://kashishg173.github.io/Game-with-Hand-distance-measurement/",
        "is_featured": False,
        "display_order": 2,
    },
]

# (source_type, source_label, title, content, project_slug_or_None)
DOCUMENTS = [
    (
        "resume",
        "Resume / Summary",
        "Kashish's current role",
        "Kashish Gupta's current role is Software Engineer at xFanatical, working remotely.",
        None,
    ),
    (
        "resume",
        "Resume / Summary",
        "Kashish's education",
        "Kashish Gupta's educational background is a Bachelor of Technology in Computer Science "
        "and Engineering from Madan Mohan Malaviya University of Technology, Gorakhpur "
        "(2021-2025, CGPA 8.18).",
        None,
    ),
    (
        "resume",
        "xFanatical / Software Engineer",
        "Current role at xFanatical: Service Account automation (key achievement)",
        "Kashish's key achievement at xFanatical was contributing significantly to delivering a "
        "high-risk Service Account automation capability: across research, technical design, "
        "development, testing, and code reviews: to enable previously unsupported Google Workspace "
        "automation use cases through domain-wide delegation.",
        None,
    ),
    (
        "resume",
        "xFanatical / Software Engineer",
        "Current role at xFanatical: Google Workspace integrations",
        "As a Software Engineer at xFanatical (May 2025 - present, remote), Kashish designed and "
        "implemented 10+ enterprise Google Workspace integrations using Google Admin SDK, Google "
        "Workspace APIs, OAuth 2.0, and Google Cloud Platform to automate administrative workflows.",
        None,
    ),
    (
        "resume",
        "xFanatical / Software Engineer",
        "Current role at xFanatical: backend API development",
        "Kashish designed and integrated 15+ REST APIs and backend services using Node.js, "
        "Express.js, MongoDB, Redis, RabbitMQ, and Docker, applying asynchronous processing, "
        "caching, idempotency, and scalable service patterns.",
        None,
    ),
    (
        "resume",
        "xFanatical / Software Engineer",
        "Current role at xFanatical: RAG and AI initiatives",
        "Kashish contributed to the architecture of an enterprise AI assistant at xFanatical, "
        "defining RAG workflows using LLMs, semantic search, embeddings, metadata filtering, vector "
        "retrieval, and role-aware knowledge access.",
        None,
    ),
    (
        "resume",
        "xFanatical / Software Engineer",
        "Current role at xFanatical: technical research and proof-of-concepts",
        "Kashish conducted technical research, feasibility studies, and proof-of-concepts across "
        "Google Cloud, Google Admin APIs, Google Apps Script, AWS services, and enterprise "
        "automation to validate platform capabilities and support feature development.",
        None,
    ),
    (
        "resume",
        "xFanatical / Software Engineer",
        "Current role at xFanatical: documentation and process",
        "Kashish authored 10+ technical design documents, API contracts, implementation plans, and "
        "migration strategies, while contributing to code reviews, testing, debugging, Agile "
        "delivery, and production issue resolution.",
        None,
    ),
    (
        "resume",
        "xFanatical / Software Engineer Trainee",
        "Trainee role at xFanatical: full-stack development",
        "Kashish's role before her current Software Engineer position was Software Engineer "
        "Trainee at xFanatical (May 2025 - August 2025, remote). In that role, Kashish built "
        "full-stack applications using Vue.js, Vuetify, Node.js, Express.js, and MongoDB while "
        "learning enterprise software development practices in an Agile environment.",
        None,
    ),
    (
        "resume",
        "xFanatical / Software Engineer Trainee",
        "Trainee role at xFanatical: Google Workspace research",
        "During the trainee role, Kashish conducted technical research and feasibility studies on "
        "Google Workspace administration, APIs, and enterprise automation to support product planning "
        "and feature development, and developed proof-of-concepts using Google Admin APIs and Google "
        "Apps Script to validate technical solutions.",
        None,
    ),
    (
        "project",
        "Project / Personal Portfolio with RAG Assistant",
        "Personal Portfolio Website: RAG-powered chat assistant",
        "Kashish designed and built her personal portfolio with a RAG assistant (this site, with "
        "the 'Ask Kashish' chat): a Vue 3 + Pinia front end on Firebase and three FastAPI "
        "microservices on Cloud Run that scale independently (public API, RAG service on PostgreSQL + "
        "pgvector, LLM worker on Gemini). The chat assistant answers only from a 29-document verified "
        "knowledge base. She wrote a 53-question eval set covering answers, retrieval, prompt injection "
        "and off-topic requests; current results are 50/53 end to end, 25/25 Q&A, 9/9 injection "
        "attempts refused and 97% top-5 retrieval accuracy, and she used it to tune a similarity "
        "threshold that turns away off-topic questions before they reach the LLM. Repeat questions are "
        "answered from a Redis cache, cutting latency from about 9 s to 3 ms; per-visitor rate limits "
        "(3/min, 10/day) and a 30-call daily LLM cap keep running costs inside free tiers. It is secured "
        "with fail-closed authentication, per-service least-privilege IAM and CSP headers, uses a "
        "PostgreSQL schema with Alembic migrations, and runs GitHub Actions CI on every push and pull "
        "request.",
        "portfolio-website",
    ),
    (
        "project",
        "Project / LMS AI",
        "LMS AI: multi-tenant AI CRM platform",
        "LMS AI is a multi-tenant AI-enabled CRM platform supporting 3 user roles, secure "
        "authentication, and tenant-isolated access to business data.",
        "lms-ai",
    ),
    (
        "project",
        "Project / LMS AI",
        "LMS AI: RAG Q&A system",
        "LMS AI includes an AI-powered RAG Q&A system using OpenAI LLMs and the text-embedding-3-small "
        "model to retrieve relevant information from lead documents, profiles, and comments using "
        "top-5 cosine-similarity search.",
        "lms-ai",
    ),
    (
        "project",
        "Project / LMS AI",
        "LMS AI: AI Email Composer",
        "LMS AI includes an AI Email Composer that generates personalized sales content using CRM "
        "context, configurable generation parameters, and dynamic placeholder mapping.",
        "lms-ai",
    ),
    (
        "project",
        "Project / LMS AI",
        "LMS AI: API and backend architecture",
        "LMS AI built 8 AI-specific REST endpoints as part of a 49-endpoint FastAPI platform, with "
        "MongoDB-based embedding storage, semantic query caching, and tenant-scoped retrieval for "
        "efficient and secure AI workflows. Built with FastAPI, Next.js, React, PyMongo, NumPy, "
        "and Pydantic.",
        "lms-ai",
    ),
    (
        "project",
        "Project / Hand Distance Measurement Game",
        "Hand gesture game: real-time tracking",
        "Kashish built an interactive hand gesture-based game using OpenCV 4.5 for real-time image "
        "processing and MediaPipe Hands for accurate hand tracking, using the cvzone, NumPy, and "
        "Matplotlib libraries.",
        "hand-distance-game",
    ),
    (
        "project",
        "Project / Hand Distance Measurement Game",
        "Hand gesture game: scoring system",
        "The game implements a dynamic scoring system with a 2-second reaction time, tracking the "
        "maximum score starting from 0. The HandDetector module is configured with a detection "
        "confidence threshold of 0.8 and a maximum of 1 tracked hand for accurate tracking.",
        "hand-distance-game",
    ),
    (
        "resume",
        "Skills / Languages",
        "Programming languages",
        "Kashish's programming languages include Python, JavaScript, SQL, C, and C++.",
        None,
    ),
    (
        "resume",
        "Skills / Backend & APIs",
        "Backend and API skills",
        "Kashish's backend skills include Node.js, Express.js, FastAPI, REST APIs, microservices, "
        "asynchronous processing, and API design.",
        None,
    ),
    (
        "resume",
        "Skills / AI & GenAI",
        "AI and GenAI skills",
        "Kashish's AI/GenAI experience includes LLMs, RAG, LangChain, LangGraph, semantic search, "
        "embeddings, vector retrieval, machine learning, deep learning, BERT, and Streamlit.",
        None,
    ),
    (
        "resume",
        "Skills / Cloud & Infrastructure",
        "Cloud and infrastructure skills",
        "Kashish has experience with Google Cloud Platform (GCP), AWS, Docker, RabbitMQ, and Redis.",
        None,
    ),
    (
        "resume",
        "Skills / Security & Identity",
        "Security and identity skills",
        "Kashish's security and identity experience includes IAM, OAuth 2.0, RBAC, Service "
        "Accounts, domain-wide delegation, and access control.",
        None,
    ),
    (
        "resume",
        "Skills / Databases & Data",
        "Database and data skills",
        "Kashish's database and data experience includes MongoDB, MySQL, Pandas, and NumPy.",
        None,
    ),
    (
        "resume",
        "Skills / Frontend",
        "Frontend skills",
        "Kashish's frontend skills include React, Next.js, Vue.js, Vuetify, and Pinia.",
        None,
    ),
    (
        "resume",
        "Skills / Tools",
        "Development tools Kashish uses",
        "The development tools Kashish uses day to day are Git and Postman.",
        None,
    ),
    (
        "resume",
        "Skills / Software Engineering",
        "Software engineering practices and methodology",
        "Kashish follows the Agile/Scrum development methodology. Her software engineering "
        "practices and experience include object-oriented programming (OOP), system design, "
        "technical documentation, testing, code reviews, and data structures & algorithms.",
        None,
    ),
    (
        "resume",
        "Certifications",
        "Certifications and badges",
        "Kashish holds the following certifications: IBM RAG & Agentic AI (Coursera), Generative AI "
        "with Large Language Models (Coursera), Machine Learning and Data Science (GeeksForGeeks), "
        "Prompt Engineering (DeepLearning.AI), Multi AI Agent Systems with CrewAI (DeepLearning.AI), "
        "and Scientific Computing with Python (FreeCodeCamp).",
        None,
    ),
    (
        "resume",
        "Achievements",
        "Academic and community achievements",
        "Kashish achieved All India Rank 13 in the NPTEL 'Programming in Modern C++' exam and AIR 41 "
        "in NPTEL 'Introduction to Machine Learning'. She presented a session on Generative AI as a "
        "speaker at a GDSC event on May 27, 2024, and has solved 400+ questions on GeeksForGeeks and "
        "Code360.",
        None,
    ),
    (
        "resume",
        "Positions of Responsibility",
        "Leadership and extracurricular roles",
        "Kashish served as Girls Captain for Table Tennis (June 2024 - May 2025), as a Fest "
        "Coordinator on the organizing team for Abhyudaya (Jan-March 2024 and Jan-April 2023), and as "
        "Event Coordinator for the 'Hermosa' fashion event.",
        None,
    ),
]


def run():
    with httpx.Client(base_url=RAG_SERVICE_URL, timeout=30.0, headers=AUTH_HEADERS) as client:
        for p in PROJECTS:
            response = client.put("/internal/portfolio/projects", json=p)
            response.raise_for_status()
            action = "Inserted" if response.json()["created"] else "Updated"
            print(f"{action} project: {p['slug']}")

        for source_type, source_label, title, content, project_slug in DOCUMENTS:
            response = client.put(
                "/internal/portfolio/documents",
                json={
                    "source_type": source_type,
                    "source_label": source_label,
                    "title": title,
                    "content": content,
                    "project_slug": project_slug,
                },
            )
            response.raise_for_status()
            action = "Inserted" if response.json()["created"] else "Updated"
            print(f"{action} document: {title}")

        # Remove anything no longer in this file (e.g. a renamed project or document),
        # so stale entries don't linger next to their replacements.
        keep_slugs = {p["slug"] for p in PROJECTS}
        for p in client.get("/internal/portfolio/projects").json():
            if p["slug"] not in keep_slugs:
                client.delete(f"/internal/portfolio/projects/{p['slug']}").raise_for_status()
                print(f"Removed old project: {p['slug']}")
        keep_titles = {d[2] for d in DOCUMENTS}
        for d in client.get("/internal/portfolio/documents").json():
            if d["title"] not in keep_titles:
                client.delete(f"/internal/portfolio/documents/{d['id']}").raise_for_status()
                print(f"Removed old document: {d['title']}")

    print(f"\nDone. {len(PROJECTS)} projects, {len(DOCUMENTS)} documents seeded.")


if __name__ == "__main__":
    run()
