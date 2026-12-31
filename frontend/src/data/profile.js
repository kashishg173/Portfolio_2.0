// Static portfolio content shown on the home page. Project data comes from
// the API; everything here is factual and mirrors the resume.

import lmsAi from '../assets/projects/lms-ai.webp'
import portfolioSite from '../assets/projects/portfolio-website.webp'
import portfolioSiteWebm from '../assets/projects/portfolio-website.webm'
import portfolioSiteMp4 from '../assets/projects/portfolio-website.mp4'
import handGame from '../assets/projects/hand-distance-game.webp'
import handGameWebm from '../assets/projects/hand-distance-game.webm'
import handGameMp4 from '../assets/projects/hand-distance-game.mp4'

export const contactLinks = {
  email: 'kashishg173@gmail.com',
  github: 'https://github.com/kashishg173',
  linkedin: 'https://www.linkedin.com/in/kashish-gupta173/',
  resume: '/resume.pdf',
}

// Opens Gmail's compose window addressed to Kashish (works without a
// desktop mail app, unlike mailto:).
export const gmailComposeUrl = `https://mail.google.com/mail/?view=cm&fs=1&to=${encodeURIComponent(contactLinks.email)}`

export const story = {
  intro:
    'Software Engineer at xFanatical, working remotely since May 2025. I design and build backend services, ' +
    'enterprise Google Workspace integrations, and RAG-based AI systems: most recently contributing to the ' +
    'architecture of an enterprise AI assistant (RAG workflows, semantic search, embeddings, vector retrieval, ' +
    'role-aware knowledge access) and delivering a high-risk Service Account automation capability enabling ' +
    'previously unsupported Google Workspace automation through domain-wide delegation.',
  journey: [
    {
      when: 'May 2025 to Present',
      title: 'Software Engineer',
      org: 'xFanatical',
      detail: 'Backend services, Google Workspace integrations and RAG-based AI systems.',
      tags: ['Remote'],
      ask: 'What is your current role?',
    },
    {
      when: '2021 to 2025',
      title: 'B.Tech, Computer Science & Engineering',
      org: 'Madan Mohan Malaviya University of Technology',
      tags: ['CGPA 8.18'],
      ask: "What's your educational background?",
    },
  ],}

// seal: issuer initials on the wax seal · featured: the AI-relevant ones (gold seal)
export const certifications = [
  { name: 'IBM RAG & Agentic AI', issuer: 'IBM', seal: 'IBM', featured: true, url: 'https://drive.google.com/file/d/1CRels3_46PCLKDnr7jlzDa6rkqjwfdee/view' },
  { name: 'Generative AI with Large Language Models', issuer: 'DeepLearning.AI & AWS · Coursera', seal: 'DL', featured: true, url: 'https://www.coursera.org/account/accomplishments/verify/QGTW2QKRAXNG' },
  { name: 'Multi AI Agent Systems with CrewAI', issuer: 'DeepLearning.AI', seal: 'DL', featured: true, url: 'https://www.deeplearning.ai/accomplishments/b8d0ed8b-4d2e-413d-83d6-a86fcb9e8292' },
  { name: 'Prompt Engineering', issuer: 'DeepLearning.AI', seal: 'DL', url: 'https://www.deeplearning.ai/accomplishments/793219eb-22db-49d8-beda-f6f9c97aae11' },
  { name: 'Machine Learning and Data Science', issuer: 'Certificate', seal: 'ML', url: 'https://drive.google.com/file/d/1zhRW-_6B2gs0G4tHZ-ndptDkGMQoHtTg/view' },
  { name: 'Scientific Computing with Python', issuer: 'freeCodeCamp', seal: 'fCC', url: 'https://www.freecodecamp.org/certification/kashishg173/scientific-computing-with-python-v7' },
]

// Recognition shelf. Exam ranks deliberately limited to the NPTEL toppers
// (GATE / JEE ranks left out per current placement guidance).
export const honours = [
  { title: 'Runner-up & Best Design', detail: 'xFanatical internal hackathon · "Design Rockstar" award', when: '2026' },
  { title: 'Hackathon Winner', detail: 'xFanatical internal hackathon', when: '2025' },
  { title: 'All India Rank 13', detail: 'NPTEL · Programming in Modern C++', when: 'NPTEL' },
  { title: 'All India Rank 41', detail: 'NPTEL · Introduction to Machine Learning', when: 'NPTEL' },
  { title: 'Speaker · Generative AI', detail: 'Google Developer Student Clubs', when: '2024' },
]

// Compact toolkit (replaces the old skills grid; the full stack is shown per project).
export const toolkit = [
  { area: 'AI / ML', items: 'LLMs, RAG, LangChain, LangGraph, embeddings, vector search' },
  { area: 'Backend', items: 'Python, FastAPI, Node.js, REST APIs, microservices' },
  { area: 'Cloud', items: 'GCP, AWS, Docker, Redis, RabbitMQ' },
  { area: 'Frontend', items: 'Vue, React, Next.js' },
  { area: 'Security', items: 'OAuth 2.0, IAM, RBAC, domain-wide delegation' },
]

// Real product screenshots, keyed by project slug. Projects without one
// show an engraved placeholder instead of an invented image.
export const projectScreenshots = {
  'lms-ai': lmsAi,
  'portfolio-website': portfolioSite,
  'hand-distance-game': handGame,
}

// Short muted screen recordings of the real product, played on hover (cards)
// or automatically (project pages). WebM first, MP4 for Safari.
export const projectVideos = {
  'portfolio-website': { webm: portfolioSiteWebm, mp4: portfolioSiteMp4 },
  'hand-distance-game': { webm: handGameWebm, mp4: handGameMp4 },
}

// Internal "try it" links for projects that live inside this site.
export const projectInternalDemos = {
  'portfolio-website': '/ai-lab',
}

// Category per project slug, used by the "View all" archive filter.
// Projects not listed here fall under "Other".
export const projectCategories = {
  'portfolio-website': 'Full-Stack · RAG',
  'lms-ai': 'AI',
  'hand-distance-game': 'Computer Vision',
}

// "Ask about this" questions for project cards. Each was checked against the
// evaluation suite (answered with the correct source), so a recruiter who
// clicks one gets a real answer, not a refusal.
export const projectQuestions = {
  'lms-ai': 'Tell me about the LMS AI project.',
  'portfolio-website': 'What did you build with RAG?',
  'hand-distance-game': 'Tell me about the hand gesture game project.',
}
