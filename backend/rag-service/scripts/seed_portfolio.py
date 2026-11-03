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

PROJECTS = [
    {
        "slug": "lms-ai",
        "name": "LMS AI — Multi-Tenant CRM & Lead Management Platform",
        "summary": (
            "A multi-tenant CRM platform with 3 user roles, role-based access control (RBAC), "
            "secure authentication, and end-to-end lead management workflows."
        ),
        "architecture_notes": (
            "Next.js/React frontend with a strongly typed client using TanStack React Query for "
            "server-state management, talking to a FastAPI backend. Includes an AI CRM Copilot built "
            "with Retrieval-Augmented Generation (RAG) that answers natural-language queries across "
            "leads, employees, and activity logs while enforcing role-based permissions, plus an AI "
            "Email Composer that generates personalized sales emails from CRM context with configurable "
            "tone/length and automatic placeholder mapping."
        ),
        "tradeoffs": None,
        "tech_stack": ["Next.js", "React", "FastAPI", "TanStack React Query", "RAG"],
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
        "demo_url": None,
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
        "Current role at xFanatical: Google Workspace integrations",
        "As a Software Engineer at xFanatical (May 2025 - present, remote), Kashish designed and "
        "implemented 10+ enterprise Google Workspace integrations using Google Admin SDK, Calendar "
        "APIs, OAuth 2.0, IAM, and Google Cloud Platform to automate administrative workflows.",
        None,
    ),
    (
        "resume",
        "xFanatical / Software Engineer",
        "Current role at xFanatical: Service Account automation",
        "Kashish architected and developed Service Account handling automations at xFanatical, "
        "including domain-wide delegation, ACL management, validation, rollback mechanisms, and "
        "secure permission handling.",
        None,
    ),
    (
        "resume",
        "xFanatical / Software Engineer",
        "Current role at xFanatical: backend API development",
        "Kashish designed, developed, and integrated 15+ RESTful APIs with MongoDB while building "
        "scalable backend services using Node.js, Redis, RabbitMQ, asynchronous processing, "
        "idempotency, and caching techniques.",
        None,
    ),
    (
        "resume",
        "xFanatical / Software Engineer",
        "Current role at xFanatical: RAG and AI initiatives",
        "Kashish contributed to AI initiatives at xFanatical by designing Retrieval-Augmented "
        "Generation (RAG) architecture, semantic search workflows, metadata filtering, and vector "
        "retrieval strategies for enterprise knowledge assistants.",
        None,
    ),
    (
        "resume",
        "xFanatical / Software Engineer",
        "Current role at xFanatical: documentation and process",
        "Kashish authored 10+ technical design documents, API contracts, implementation plans, and "
        "migration strategies, while participating in Agile development, code reviews, testing, "
        "debugging, and production issue resolution.",
        None,
    ),
    (
        "resume",
        "xFanatical / Software Engineer Trainee",
        "Trainee role at xFanatical: full-stack development",
        "Kashish's role before his current Software Engineer position was Software Engineer "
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
        "Project / LMS AI",
        "LMS AI: multi-tenant CRM platform",
        "LMS AI is a multi-tenant CRM and lead management platform built with Next.js, React, and "
        "FastAPI. It supports 3 user roles with role-based access control (RBAC), secure "
        "authentication, and end-to-end lead management workflows.",
        "lms-ai",
    ),
    (
        "project",
        "Project / LMS AI",
        "LMS AI: RAG-powered CRM Copilot",
        "LMS AI includes an AI CRM Copilot using Retrieval-Augmented Generation (RAG) to answer "
        "natural-language queries across leads, employees, and activity logs, while enforcing "
        "role-based permissions so users only see data they're authorized to access.",
        "lms-ai",
    ),
    (
        "project",
        "Project / LMS AI",
        "LMS AI: AI Email Composer",
        "LMS AI includes an AI Email Composer that generates personalized sales emails using CRM "
        "context, with configurable tone and length, and automatic placeholder mapping.",
        "lms-ai",
    ),
    (
        "project",
        "Project / LMS AI",
        "LMS AI: API and frontend architecture",
        "LMS AI integrates 20+ REST APIs with a strongly typed frontend, using TanStack React Query "
        "for scalable server-state management against a FastAPI backend.",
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
        "Skills / Languages & Frontend",
        "Programming languages and frontend skills",
        "Kashish's programming languages include Python, JavaScript, SQL, C, and C++. Frontend "
        "skills include Vue.js, Vuetify, Pinia, HTML5, and CSS3.",
        None,
    ),
    (
        "resume",
        "Skills / Backend & Databases",
        "Backend and database skills",
        "Kashish's backend skills include Node.js, Express.js, and REST API design. Database "
        "experience includes MongoDB, MySQL, and Redis.",
        None,
    ),
    (
        "resume",
        "Skills / Cloud & Google Workspace",
        "Cloud and Google Workspace skills",
        "Kashish has experience with Google Cloud Platform (GCP), Google Admin SDK, Google Workspace "
        "APIs, Google Calendar API, OAuth 2.0, and IAM (Identity and Access Management).",
        None,
    ),
    (
        "resume",
        "Skills / AI & Machine Learning",
        "AI and machine learning skills",
        "Kashish's AI/ML experience includes TensorFlow, BERT, Scikit-learn, OpenCV, Streamlit, "
        "Pandas, NumPy, machine learning, deep learning, and large language models (LLMs).",
        None,
    ),
    (
        "resume",
        "Skills / Tools & Software Engineering",
        "Development tools Kashish uses",
        "The development tools Kashish uses day to day are Git, Docker, RabbitMQ, Postman, and "
        "Excel.",
        None,
    ),
    (
        "resume",
        "Skills / Tools & Software Engineering",
        "Software engineering practices and methodology",
        "Kashish follows the Agile/Scrum development methodology. His software engineering "
        "practices and experience include data structures & algorithms, object-oriented "
        "programming (OOP), microservices architecture, technical documentation, REST API design, "
        "and system design fundamentals.",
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
        "in NPTEL 'Introduction to Machine Learning'. He presented a session on Generative AI as a "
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
    with httpx.Client(base_url=RAG_SERVICE_URL, timeout=30.0) as client:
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

    print(f"\nDone. {len(PROJECTS)} projects, {len(DOCUMENTS)} documents seeded.")


if __name__ == "__main__":
    run()
