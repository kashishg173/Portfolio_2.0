<script setup>
// A quiet "ask the archive" line in the hero: the chatbot, without a big
// chat window. The placeholder cycles through real recruiter questions;
// submitting an empty box asks the one currently shown.
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { RouterLink } from 'vue-router'
import { sendChatMessage } from '../lib/api'
import { createTurnstile } from '../lib/turnstile'
import { gmailComposeUrl } from '../data/profile'

const MAX_CHARS = 400
const NO_ANSWER = "I don't have verified information for that."
// Every one of these passed the evaluation suite (correct source, no refusal).
const PROMPTS = [
  'What did you build with RAG?',
  'What is your current role?',
  'Tell me about the LMS AI project.',
  'What cloud platforms have you worked with?',
  'What academic achievements do you have?',
]

const input = ref('')
const promptIndex = ref(0)
const loading = ref(false)
const answer = ref(null) // { question, text, fallback }
const turnstileRef = ref(null)
let turnstile = null
let rotateTimer = null
const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches

onMounted(() => {
  if (!reduceMotion) {
    rotateTimer = setInterval(() => {
      if (!input.value) promptIndex.value = (promptIndex.value + 1) % PROMPTS.length
    }, 3600)
  }
})
onBeforeUnmount(() => {
  clearInterval(rotateTimer)
  turnstile?.destroy()
})

// The bot check only loads once someone shows intent to ask.
function prepare() {
  turnstile ??= createTurnstile(turnstileRef.value)
}

async function ask() {
  const question = (input.value.trim() || PROMPTS[promptIndex.value]).slice(0, MAX_CHARS)
  if (loading.value) return
  prepare()
  loading.value = true
  answer.value = null
  try {
    let token = null
    try {
      token = await turnstile.getToken()
    } catch {
      /* the server decides; a cached answer may still come back */
    }
    const result = await sendChatMessage(question, token)
    const fallback = result.status === 'unavailable' || result.answer.trim() === NO_ANSWER
    answer.value = { question, text: result.answer, fallback }
    input.value = ''
  } catch (e) {
    answer.value = { question, text: e.detail || 'Something went wrong: please try again.', fallback: true }
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="hero-ask">
    <form class="hero-ask__form" role="search" aria-label="Ask about Kashish's work" @submit.prevent="ask">
      <svg viewBox="0 0 22 34" class="hero-ask__quill" aria-hidden="true">
        <path d="M3 33 C 7 22, 12 12, 20 1" fill="none" stroke="currentColor" stroke-width="1.6" />
        <path d="M20 1 C 13 4, 8 11, 6 20 M20 1 C 19 8, 15 15, 9 22" fill="none" stroke="currentColor" stroke-width="1.2" />
      </svg>
      <label for="hero-ask-input" class="sr-only">Ask a question about Kashish's work</label>
      <input
        id="hero-ask-input"
        v-model="input"
        type="text"
        :maxlength="MAX_CHARS"
        :placeholder="PROMPTS[promptIndex]"
        autocomplete="off"
        class="hero-ask__input"
        @focus="prepare"
      />
      <button type="submit" class="hero-ask__send" :disabled="loading" aria-label="Ask">
        <span v-if="!loading" aria-hidden="true">&rarr;</span>
        <span v-else class="hero-ask__dots" aria-hidden="true"><i></i><i></i><i></i></span>
      </button>
    </form>
    <p class="hero-ask__hint">Ask the archive about my work. Answers come only from verified facts.</p>
    <!-- Turnstile mounts here; invisible unless a check needs a click -->
    <div ref="turnstileRef"></div>

    <Transition name="hero-ask-card">
      <article v-if="answer" class="hero-ask__card" aria-live="polite">
        <p class="hero-ask__kick">{{ answer.fallback ? 'A note from the archive' : 'From the archive' }}</p>
        <p class="hero-ask__q">“{{ answer.question }}”</p>
        <p class="hero-ask__text">{{ answer.text }}</p>
        <div class="hero-ask__actions">
          <RouterLink to="/ai-lab" class="hero-ask__link">Continue in the AI Lab &rarr;</RouterLink>
          <a v-if="answer.fallback" :href="gmailComposeUrl" target="_blank" rel="noopener" class="hero-ask__link">
            Send an Owl instead &#8599;
          </a>
          <button type="button" class="hero-ask__close" @click="answer = null">Close</button>
        </div>
      </article>
    </Transition>
  </div>
</template>

<style scoped>
.hero-ask {
  max-width: 36rem;
}

.hero-ask__form {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  padding: 0.35rem 0.35rem 0.35rem 0.9rem;
  border: 1px solid var(--line-strong);
  border-radius: 999px;
  background: rgb(16 24 32 / 0.55);
  backdrop-filter: blur(6px);
  transition: border-color 0.2s, background-color 0.2s;
}
.hero-ask__form:focus-within {
  border-color: var(--accent);
  background: rgb(16 24 32 / 0.75);
}

.hero-ask__quill {
  flex: none;
  width: 0.85rem;
  height: 1.3rem;
  color: var(--accent);
}

.hero-ask__input {
  flex: 1;
  min-width: 0;
  min-height: 2.5rem;
  background: transparent;
  color: var(--fg);
  font-size: 0.95rem;
}
.hero-ask__input::placeholder {
  color: var(--fg-muted);
  font-style: italic;
}
.hero-ask__input:focus {
  outline: none;
}

.hero-ask__send {
  display: grid;
  place-items: center;
  flex: none;
  width: 2.5rem;
  height: 2.5rem;
  border-radius: 999px;
  background: var(--accent);
  color: #101820;
  font-size: 1.05rem;
  transition: transform 0.2s;
}
.hero-ask__send:hover:not(:disabled) {
  transform: translateX(2px);
}

.hero-ask__dots {
  display: flex;
  gap: 3px;
}
.hero-ask__dots i {
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: currentColor;
  animation: hero-ask-dot 1s ease-in-out infinite;
}
.hero-ask__dots i:nth-child(2) { animation-delay: 0.15s; }
.hero-ask__dots i:nth-child(3) { animation-delay: 0.3s; }
@keyframes hero-ask-dot {
  0%, 100% { opacity: 0.3; }
  50% { opacity: 1; }
}

.hero-ask__hint {
  margin-top: 0.55rem;
  padding-left: 1rem;
  font-size: 0.8rem;
  color: var(--fg-muted);
}

.hero-ask__card {
  margin-top: 1rem;
  padding: 1.1rem 1.25rem 0.9rem;
  border-radius: 10px;
  background: linear-gradient(180deg, #f7f1e4, #efe6d3);
  color: #2f2920;
  box-shadow: 0 18px 36px -14px rgb(0 0 0 / 0.7);
}
.hero-ask__kick {
  font-family: 'Cinzel', serif;
  font-size: 0.6875rem;
  font-weight: 500;
  letter-spacing: 0.24em;
  text-transform: uppercase;
  color: #7c5e26;
}
.hero-ask__q {
  margin-top: 0.35rem;
  font-family: 'Cormorant Garamond', serif;
  font-style: italic;
  font-size: 1.05rem;
  color: #5c4a2a;
}
.hero-ask__text {
  margin-top: 0.35rem;
  font-size: 0.95rem;
  white-space: pre-line;
  overflow-wrap: anywhere;
}
.hero-ask__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.4rem 1rem;
  margin-top: 0.75rem;
  padding-top: 0.6rem;
  border-top: 1px solid rgb(124 94 38 / 0.25);
}
.hero-ask__link {
  font-size: 0.8125rem;
  font-weight: 600;
  color: #7c5e26;
}
.hero-ask__link:hover {
  text-decoration: underline;
  text-underline-offset: 3px;
}
.hero-ask__close {
  margin-left: auto;
  font-size: 0.8125rem;
  color: #6b5a3c;
}

.hero-ask-card-enter-active,
.hero-ask-card-leave-active {
  transition: opacity 0.35s ease, translate 0.35s var(--ease-emphasized);
}
.hero-ask-card-enter-from,
.hero-ask-card-leave-to {
  opacity: 0;
  translate: 0 8px;
}

@media (prefers-reduced-motion: reduce) {
  .hero-ask-card-enter-active,
  .hero-ask-card-leave-active,
  .hero-ask__dots i {
    transition: none;
    animation: none;
  }
}
</style>
