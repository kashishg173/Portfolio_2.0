<script setup>
import { ref, computed, nextTick, watch, onMounted, onBeforeUnmount } from 'vue'
import { sendChatMessage } from '../lib/api'
import { createTurnstile } from '../lib/turnstile'
import { gmailComposeUrl } from '../data/profile'

const MAX_CHARS = 400 // must match api-service's MAX_MESSAGE_CHARS
const NO_ANSWER = "I don't have verified information for that."
const WORD_MS = 28 // typewriter speed

const SUGGESTED_QUESTIONS = [
  { title: 'RAG experience', question: 'What did you build with RAG?' },
  { title: 'Current role', question: 'What is your current role at xFanatical?' },
  { title: 'LMS AI project', question: 'Tell me about the LMS AI project.' },
  { title: 'Tech stack', question: 'What backend technologies do you use?' },
]

// { id, role: 'user' | 'assistant', text, words?, shown?, sources?, fallback?, copied? }
const messages = ref([])
const inputValue = ref('')
const loading = ref(false)
const remaining = ref(null)
const inputRef = ref(null)
const threadRef = ref(null)
const turnstileRef = ref(null)
let turnstile = null
let nextId = 0
let typingTimer = null

const reduceMotion = typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches
const nearLimit = computed(() => inputValue.value.length > MAX_CHARS - 80)

onMounted(() => {
  turnstile = createTurnstile(turnstileRef.value)
})
onBeforeUnmount(() => {
  turnstile?.destroy()
  clearInterval(typingTimer)
})

watch(loading, (isLoading) => {
  if (!isLoading) nextTick(() => inputRef.value?.focus())
})

async function scrollToBottom() {
  await nextTick()
  threadRef.value?.scrollTo({ top: threadRef.value.scrollHeight, behavior: reduceMotion ? 'auto' : 'smooth' })
}

function autoGrow() {
  const el = inputRef.value
  if (!el) return
  el.style.height = 'auto'
  el.style.height = `${Math.min(el.scrollHeight, 160)}px`
}

function onKeydown(e) {
  if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
    e.preventDefault()
    submit()
  }
}

// One entry per source label — several retrieved chunks often share a source.
function uniqueSources(sources = []) {
  const seen = new Set()
  return sources.filter((s) => !seen.has(s.source_label) && seen.add(s.source_label))
}

function reveal(message) {
  clearInterval(typingTimer)
  if (reduceMotion) {
    message.shown = message.words.length
    return
  }
  typingTimer = setInterval(() => {
    message.shown += 1
    if (message.shown % 6 === 0) scrollToBottom()
    if (message.shown >= message.words.length) {
      clearInterval(typingTimer)
      scrollToBottom()
    }
  }, WORD_MS)
}

function addAnswer(text, { sources = [], fallback = false } = {}) {
  messages.value.push({
    id: nextId++,
    role: 'assistant',
    text,
    words: text.split(/(\s+)/), // keep whitespace (incl. newlines) between words
    shown: 0,
    sources: uniqueSources(sources),
    fallback,
    copied: false,
  })
  // reveal the reactive proxy, not the raw object, so updates re-render
  reveal(messages.value[messages.value.length - 1])
}

async function submit(text) {
  const question = (text ?? inputValue.value).trim().slice(0, MAX_CHARS)
  if (!question || loading.value) return

  inputValue.value = ''
  nextTick(autoGrow)
  messages.value.push({ id: nextId++, role: 'user', text: question })
  loading.value = true
  scrollToBottom()

  try {
    let token = null
    try {
      token = await turnstile.getToken()
    } catch {
      // Blocked by an ad-blocker or failed — the server decides; a cached
      // answer may still come back without a token.
    }
    const result = await sendChatMessage(question, token)
    if (typeof result.remaining_today === 'number') remaining.value = result.remaining_today
    const fallback = result.status === 'unavailable' || result.answer.trim() === NO_ANSWER
    addAnswer(result.answer, { sources: result.sources, fallback })
  } catch (e) {
    if (e.status === 429 && /today/.test(e.detail ?? '')) remaining.value = 0
    addAnswer(e.detail || 'Something went wrong — please try again.', { fallback: true })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

async function copyAnswer(message) {
  try {
    await navigator.clipboard.writeText(message.text)
    message.copied = true
    setTimeout(() => (message.copied = false), 1800)
  } catch {
    /* clipboard blocked — nothing useful to do */
  }
}

function newChat() {
  clearInterval(typingTimer)
  messages.value = []
  inputValue.value = ''
  nextTick(() => {
    autoGrow()
    inputRef.value?.focus()
  })
}
</script>

<template>
  <div class="chat flex h-[calc(100svh-9rem)] max-h-[48rem] min-h-[26rem] flex-col md:h-[70vh]">
    <!-- header -->
    <div class="flex items-center justify-between gap-3 pb-4">
      <p class="chat__title">Ask Kashish</p>
      <button v-if="messages.length" type="button" class="ghost-btn" @click="newChat">New chat</button>
    </div>

    <!-- empty state -->
    <div v-if="messages.length === 0" class="flex flex-1 flex-col justify-center overflow-y-auto py-4">
      <p class="empty-title">Ask me anything about my work.</p>
      <p class="mt-2 text-sm text-fg-muted">Answers come only from verified portfolio facts — every reply shows its sources.</p>
      <div class="mt-6 flex flex-wrap gap-2.5">
        <button
          v-for="item in SUGGESTED_QUESTIONS"
          :key="item.title"
          type="button"
          class="pill"
          :title="item.question"
          @click="submit(item.question)"
        >
          {{ item.title }}
        </button>
      </div>
    </div>

    <!-- thread -->
    <div v-else ref="threadRef" class="flex-1 space-y-5 overflow-x-hidden overflow-y-auto py-4 pr-1" aria-live="polite">
      <template v-for="m in messages" :key="m.id">
        <div v-if="m.role === 'user'" class="flex justify-end">
          <p class="question">{{ m.text }}</p>
        </div>

        <!-- each answer arrives as a parchment card from the archive -->
        <article v-else class="day answer" :class="{ 'is-fallback': m.fallback }">
          <p class="answer__kick">{{ m.fallback ? 'A note from the archive' : 'From the archive' }}</p>
          <p class="answer__text">{{ m.words.slice(0, m.shown).join('') }}<span v-if="m.shown < m.words.length" class="caret" aria-hidden="true"></span></p>

          <template v-if="m.shown >= m.words.length">
            <ol v-if="m.sources.length" class="seals" aria-label="Sources">
              <li v-for="(s, i) in m.sources" :key="s.source_label" class="seal">
                <span class="seal__wax" :class="{ 'is-gold': i === 0 }" aria-hidden="true">{{ i + 1 }}</span>
                {{ s.source_label }}
              </li>
            </ol>

            <div class="mt-3 flex flex-wrap items-center gap-2">
              <button v-if="!m.fallback" type="button" class="card-btn" @click="copyAnswer(m)">
                <span aria-live="polite">{{ m.copied ? 'Copied ✓' : 'Copy' }}</span>
              </button>
              <a v-if="m.fallback" :href="gmailComposeUrl" target="_blank" rel="noopener" class="card-btn">
                Send an Owl instead <span aria-hidden="true">&#8599;</span>
              </a>
            </div>
          </template>
        </article>
      </template>

      <div v-if="loading" class="thinking" role="status">
        Consulting the archives<span class="ink" aria-hidden="true"></span>
      </div>
    </div>

    <!-- composer -->
    <form class="pt-4" @submit.prevent="submit()">
      <div class="flex items-end gap-2.5">
        <textarea
          ref="inputRef"
          v-model="inputValue"
          rows="1"
          placeholder="Ask a question..."
          aria-label="Your question"
          :maxlength="MAX_CHARS"
          class="composer"
          @input="autoGrow"
          @keydown="onKeydown"
        ></textarea>
        <button type="submit" :disabled="loading || !inputValue.trim()" class="btn-primary send-btn">Send</button>
      </div>
      <div class="mt-2 flex min-h-5 items-start justify-between gap-3 text-xs text-fg-muted">
        <span>AI-generated from verified notes — may be imperfect.<span class="hidden md:inline"> · Enter to send · Shift+Enter for a new line</span></span>
        <!-- Turnstile mounts here; it stays invisible unless a check needs a click -->
        <div ref="turnstileRef"></div>
        <span class="ml-auto" aria-live="polite">
          <template v-if="nearLimit">{{ inputValue.length }}/{{ MAX_CHARS }}</template>
          <template v-else-if="remaining !== null">{{ remaining }} of 10 questions left today</template>
        </span>
      </div>
    </form>
  </div>
</template>

<style scoped>
/* A3 · Hybrid — dark frame like the page; answers arrive as parchment cards
   with wax-seal sources (matching the Credentials chapter). */
.chat {
  padding: clamp(1.25rem, 1rem + 1vw, 1.75rem);
  border: 1px solid var(--line-strong);
  border-radius: 18px;
  background: rgb(16 24 32 / 0.85);
  backdrop-filter: blur(6px);
  box-shadow: 0 30px 60px -20px rgb(0 0 0 / 0.6);
}

.empty-title {
  font-family: 'Cormorant Garamond', serif;
  font-style: italic;
  font-size: clamp(1.6rem, 1.3rem + 1vw, 2.1rem);
  line-height: 1.15;
  color: var(--fg);
}

.chat__title {
  font-family: 'Cinzel', serif;
  font-weight: 500;
  font-size: 0.8125rem;
  letter-spacing: 0.26em;
  text-transform: uppercase;
  color: var(--accent);
}

.ghost-btn {
  min-height: 2rem;
  padding: 0.25rem 0.75rem;
  border: 1px solid var(--line-strong);
  border-radius: 8px;
  font-size: 0.8125rem;
  color: var(--fg-muted);
  transition: color 0.2s, border-color 0.2s;
}
.ghost-btn:hover {
  color: var(--fg);
  border-color: var(--accent);
}

.pill {
  min-height: 2.5rem;
  padding: 0.4rem 1rem;
  border: 1px solid var(--line-strong);
  border-radius: 999px;
  font-size: 0.875rem;
  color: var(--fg);
  transition: border-color 0.2s, background-color 0.2s;
}
.pill:hover {
  border-color: var(--accent);
  background: rgb(201 166 107 / 0.08);
}

.question {
  max-width: 75%;
  min-width: 0;
  padding: 0.55rem 1.1rem;
  border: 1px solid var(--line-strong);
  border-radius: 1.25rem;
  background: rgb(201 166 107 / 0.06);
  font-size: 0.95rem;
  color: var(--fg);
  white-space: pre-line;
  overflow-wrap: anywhere;
}

.answer {
  max-width: min(88%, 52rem);
  min-width: 0;
  padding: 1.1rem 1.3rem 1rem;
  border-radius: 10px;
  background: linear-gradient(180deg, #f7f1e4, #efe6d3);
  color: #2f2920;
  box-shadow: 0 14px 30px -12px rgb(0 0 0 / 0.6);
}

.answer__kick {
  font-family: 'Cinzel', serif;
  font-size: 0.6875rem;
  font-weight: 500;
  letter-spacing: 0.24em;
  text-transform: uppercase;
  color: #7c5e26;
}
.answer.is-fallback .answer__kick {
  color: #6e2420;
}

.answer__text {
  margin-top: 0.4rem;
  font-size: 0.98rem;
  white-space: pre-line;
  overflow-wrap: anywhere;
}

.seals {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem 1rem;
  margin-top: 0.9rem;
  padding-top: 0.75rem;
  border-top: 1px solid rgb(124 94 38 / 0.25);
}

.seal {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  font-size: 0.75rem;
  color: #4a3f2e;
}

.seal__wax {
  display: grid;
  place-items: center;
  flex: none;
  width: 1.5rem;
  height: 1.5rem;
  border-radius: 50%;
  font-family: 'Cinzel', serif;
  font-size: 0.625rem;
  font-weight: 600;
  color: #f5e9d0;
  background: radial-gradient(circle at 35% 30%, #a8433a, #6e2420 55%, #4a1513);
  box-shadow: 0 2px 4px rgb(0 0 0 / 0.35), inset 0 -1px 2px rgb(0 0 0 / 0.35);
}
.seal__wax.is-gold {
  color: #2b1d12;
  background: radial-gradient(circle at 35% 30%, #f0d9a4, #c9a66b 55%, #8a6a36);
}

.card-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  min-height: 2rem;
  padding: 0.2rem 0.7rem;
  border: 1px solid rgb(124 94 38 / 0.4);
  border-radius: 6px;
  font-size: 0.8125rem;
  color: #5c4a2a;
  transition: background-color 0.2s;
}
.card-btn:hover {
  background: rgb(124 94 38 / 0.1);
}

.caret {
  display: inline-block;
  width: 0.5em;
  height: 1em;
  margin-left: 2px;
  vertical-align: -0.12em;
  background: #7c5e26;
  opacity: 0.55;
}

.thinking {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  font-family: 'Cormorant Garamond', serif;
  font-style: italic;
  font-size: 1.15rem;
  color: var(--fg-muted);
}
.thinking .ink {
  width: 3rem;
  height: 2px;
  transform-origin: left;
  background: linear-gradient(90deg, var(--accent), transparent);
  animation: write 1.4s ease-in-out infinite;
}
@keyframes write {
  0% { transform: scaleX(0.1); }
  60% { transform: scaleX(1); }
  100% { transform: scaleX(0.1); opacity: 0.4; }
}
@media (prefers-reduced-motion: reduce) {
  .thinking .ink { animation: none; }
}

.composer {
  flex: 1;
  min-height: 3rem;
  padding: 0.7rem 1rem;
  border: 1px solid var(--line-strong);
  border-radius: 12px;
  background: var(--surface);
  color: var(--fg);
  resize: none;
  transition: border-color 0.2s;
}
.composer::placeholder {
  color: var(--fg-muted);
}
.composer:focus {
  outline: none;
  border-color: var(--accent);
}

.send-btn {
  min-height: 3rem;
  border-radius: 12px;
}
.send-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}
</style>
