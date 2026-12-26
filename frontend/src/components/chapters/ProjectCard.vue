<script setup>
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import { projectScreenshots, projectInternalDemos, projectCategories, projectQuestions } from '../../data/profile'
import { safeUrl } from '../../lib/safeUrl'

const props = defineProps({
  project: { type: Object, required: true },
  lead: { type: Boolean, default: false },
})

// "LMS AI — Multi-Tenant AI CRM Platform" → title + descriptor
const title = computed(() => props.project.name.split(': ')[0])
const kicker = computed(() => props.project.name.split(': ')[1] || projectCategories[props.project.slug] || '')
const screenshot = computed(() => projectScreenshots[props.project.slug])
const internalDemo = computed(() => projectInternalDemos[props.project.slug])
const askQuestion = computed(() => projectQuestions[props.project.slug] || `Tell me about the ${title.value} project.`)
const stack = computed(() => props.project.tech_stack || [])
const detail = computed(() => `/projects/${props.project.slug}`)
</script>

<template>
  <!-- Image-forward card with a parchment plate (museum-label style).
       The title is the one real link; the cover link only makes the image
       clickable for pointer users. -->
  <article class="pcard" :class="{ 'is-lead': lead }">
    <RouterLink :to="detail" class="pcard__cover" tabindex="-1" aria-hidden="true">
      <img v-if="screenshot" :src="screenshot" alt="" loading="lazy" class="pcard__img" />
      <span v-else class="pcard__placeholder">
        <svg viewBox="0 0 100 100" class="h-16 w-16" fill="none" stroke="currentColor" stroke-width="0.8">
          <circle cx="50" cy="50" r="38" />
          <circle cx="50" cy="50" r="30" stroke-dasharray="1 3" />
          <path d="M50 8 L55 45 L92 50 L55 55 L50 92 L45 55 L8 50 L45 45 Z" fill="currentColor" fill-opacity="0.15" />
        </svg>
      </span>
    </RouterLink>

    <div class="pcard__plate day">
      <p v-if="kicker" class="pcard__kicker">{{ kicker }}</p>
      <h3 class="pcard__title">
        <RouterLink :to="detail" class="pcard__link">{{ title }}</RouterLink>
      </h3>
      <div class="pcard__more">
        <div>
          <p class="pcard__summary">{{ project.summary }}</p>
          <ul class="mt-3 flex flex-wrap gap-1.5" aria-label="Tech stack">
            <li v-for="tech in stack.slice(0, 4)" :key="tech" class="chip">{{ tech }}</li>
            <li v-if="stack.length > 4" class="chip text-fg-muted">+{{ stack.length - 4 }}</li>
          </ul>
          <div class="pcard__actions">
            <span class="pcard__cta">Case study <span aria-hidden="true">&rarr;</span></span>
            <RouterLink v-if="internalDemo" :to="internalDemo" class="pcard__aux">Try it live</RouterLink>
            <RouterLink v-else :to="{ path: '/ai-lab', query: { q: askQuestion, from: 'project-card' } }" class="pcard__aux">Ask about this &rarr;</RouterLink>
            <a v-if="safeUrl(project.demo_url)" :href="safeUrl(project.demo_url)" target="_blank" rel="noopener" class="pcard__aux">Live site &#8599;</a>
            <a v-if="safeUrl(project.github_url)" :href="safeUrl(project.github_url)" target="_blank" rel="noopener" class="pcard__aux">Source &#8599;</a>
          </div>
        </div>
      </div>
    </div>
  </article>
</template>

<style scoped>
.pcard {
  position: relative;
  height: 100%;
  overflow: hidden;
  border-radius: 14px;
  background: #0c131a;
  box-shadow: 0 0 0 1px rgb(201 166 107 / 0.2), 0 22px 44px -22px rgb(0 0 0 / 0.9);
  transition: box-shadow 0.3s var(--ease-standard);
}

.pcard:hover,
.pcard:focus-within {
  box-shadow: 0 0 0 1px rgb(201 166 107 / 0.6), 0 28px 54px -22px rgb(0 0 0 / 0.95);
}

.pcard__cover {
  position: absolute;
  inset: 0;
  display: block;
}

.pcard__img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: top center;
  transition: transform 0.7s var(--ease-standard);
}

.pcard:hover .pcard__img {
  transform: scale(1.05);
}

.pcard__placeholder {
  display: grid;
  place-items: center;
  height: 100%;
  color: rgb(201 166 107 / 0.5);
  background: radial-gradient(ellipse at 50% 35%, #1d2d3c, #101820 75%);
}

/* the parchment plate floats over the image */
.pcard__plate {
  position: absolute;
  left: 12px;
  right: 12px;
  bottom: 12px;
  z-index: 2;
  padding: 0.9rem 1.1rem 1rem;
  border-radius: 10px;
  background: var(--surface);
  box-shadow: 0 10px 24px -10px rgb(0 0 0 / 0.7), inset 0 0 0 1px rgb(124 94 38 / 0.18);
}

.pcard__kicker {
  font-size: 0.6875rem;
  font-weight: 600;
  line-height: 1.3;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--accent);
}

.pcard__title {
  margin-top: 0.3rem;
  font-size: clamp(1.25rem, 1.1rem + 0.4vw, 1.5rem);
  line-height: 1.2;
}

.is-lead .pcard__title {
  font-size: clamp(1.5rem, 1.2rem + 1vw, 2.125rem);
}

/* stretched title link: the whole plate is clickable */
.pcard__link::after {
  content: '';
  position: absolute;
  inset: 0;
  z-index: 0;
}

.pcard__link:focus-visible {
  outline: none;
}

.pcard__plate:has(.pcard__link:focus-visible) {
  outline: 2px solid var(--accent);
  outline-offset: 3px;
}

/* details reveal on hover / keyboard focus; always shown on touch */
.pcard__more {
  display: grid;
  grid-template-rows: 0fr;
  opacity: 0;
  transition: grid-template-rows 0.4s var(--ease-standard), opacity 0.3s var(--ease-standard);
}

.pcard__more > div {
  overflow: hidden;
}

.pcard:hover .pcard__more,
.pcard:focus-within .pcard__more {
  grid-template-rows: 1fr;
  opacity: 1;
}

/* touch screens can't hover: cards stay image-forward (kicker + title)
   and a tap opens the case study, where the full details live */

.pcard__summary {
  margin-top: 0.5rem;
  font-size: 0.9375rem;
  line-height: 1.55;
  color: var(--fg-muted);
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.pcard__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0 1.1rem;
  margin-top: 0.5rem;
  font-size: 0.875rem;
}

.pcard__cta {
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
  min-height: 2.75rem;
  font-weight: 600;
  color: var(--accent);
}

/* secondary links sit above the stretched title link */
.pcard__aux {
  position: relative;
  z-index: 1;
  display: inline-flex;
  align-items: center;
  min-height: 2.75rem;
  color: var(--fg-muted);
  transition: color 0.2s var(--ease-standard);
}

.pcard__aux:hover {
  color: var(--fg);
}

/* phones: small bento cards keep a compact label so the screenshot shows */
@media (max-width: 767px) {
  .pcard:not(.is-lead) .pcard__plate {
    left: 8px;
    right: 8px;
    bottom: 8px;
    padding: 0.55rem 0.75rem;
  }

  .pcard:not(.is-lead) .pcard__kicker {
    display: none;
  }

  .pcard:not(.is-lead) .pcard__title {
    margin: 0;
    font-size: 1rem;
  }
}

/* lead project: a slow gold light sweeping around the edge */
@property --sweep {
  syntax: '<angle>';
  inherits: false;
  initial-value: 0deg;
}

.is-lead::after {
  content: '';
  position: absolute;
  inset: 0;
  z-index: 3;
  padding: 1.5px;
  border-radius: inherit;
  pointer-events: none;
  background: conic-gradient(from var(--sweep), transparent 0 68%, #c9a66b 80%, #f0d9a4 85%, transparent 92%);
  -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
  mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
  -webkit-mask-composite: xor;
  mask-composite: exclude;
  animation: sweep 8s linear infinite;
}

@keyframes sweep {
  to {
    --sweep: 360deg;
  }
}
</style>
