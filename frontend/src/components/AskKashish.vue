<script setup>
import { ref, nextTick, watch } from 'vue'
import { sendChatMessage } from '../lib/api'

const SUGGESTED_QUESTIONS = [
  { title: 'RAG experience', question: 'What did you build with RAG?' },
  { title: 'Current role', question: 'What is your current role at xFanatical?' },
  { title: 'LMS AI project', question: 'Tell me about the LMS AI project.' },
  { title: 'Tech stack', question: 'What backend technologies do you use?' },
]

const messages = ref([]) // { role: 'user' | 'assistant', text, sources? }
const inputValue = ref('')
const loading = ref(false)
const inputRef = ref(null)
const threadRef = ref(null)

watch(loading, (isLoading) => {
  if (!isLoading) nextTick(() => inputRef.value?.focus())
})

async function scrollToBottom() {
  await nextTick()
  threadRef.value?.scrollTo({ top: threadRef.value.scrollHeight, behavior: 'smooth' })
}

async function submit(text) {
  const question = (text ?? inputValue.value).trim()
  if (!question || loading.value) return

  inputValue.value = ''
  messages.value.push({ role: 'user', text: question })
  loading.value = true
  scrollToBottom()

  try {
    const result = await sendChatMessage(question)
    messages.value.push({ role: 'assistant', text: result.answer, sources: result.sources })
  } catch (e) {
    messages.value.push({ role: 'assistant', text: "Something went wrong — please try again.", sources: [] })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}
</script>

<template>
  <div class="flex h-[30rem] flex-col">
    <div v-if="messages.length === 0" class="flex flex-1 flex-col justify-center">
      <p class="mb-6 text-center font-display text-xl text-fg italic">Ask me anything about my experience</p>
      <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <button
          v-for="item in SUGGESTED_QUESTIONS"
          :key="item.title"
          type="button"
          class="min-h-12 rounded-xl border border-line bg-bg p-4 text-left transition-colors duration-200 hover:border-line-strong"
          @click="submit(item.question)"
        >
          <span class="block text-[0.9375rem] font-semibold text-fg">{{ item.title }}</span>
          <span class="mt-1 block text-sm text-fg-muted">{{ item.question }}</span>
        </button>
      </div>
    </div>

    <div v-else ref="threadRef" class="flex-1 space-y-4 overflow-y-auto pr-1" aria-live="polite">
      <div v-for="(m, i) in messages" :key="i" class="flex" :class="m.role === 'user' ? 'justify-end' : 'justify-start'">
        <div
          class="max-w-[85%] rounded-2xl px-4 py-3 text-[0.95rem]"
          :class="m.role === 'user'
            ? 'rounded-br-sm bg-night text-parchment'
            : 'rounded-bl-sm border border-line bg-bg text-fg-body'"
        >
          <p class="whitespace-pre-line">{{ m.text }}</p>
          <div v-if="m.sources?.length" class="mt-3 flex flex-wrap gap-1.5">
            <span
              v-for="source in m.sources"
              :key="source.document_id"
              class="chip text-[0.7rem]"
              :title="`similarity: ${source.similarity.toFixed(2)}`"
            >
              {{ source.source_label }}
            </span>
          </div>
        </div>
      </div>

      <div v-if="loading" class="flex justify-start">
        <div class="flex gap-1 rounded-2xl rounded-bl-sm border border-line bg-bg px-4 py-3.5">
          <span class="h-1.5 w-1.5 animate-bounce rounded-full bg-accent/70 [animation-delay:-0.3s]"></span>
          <span class="h-1.5 w-1.5 animate-bounce rounded-full bg-accent/70 [animation-delay:-0.15s]"></span>
          <span class="h-1.5 w-1.5 animate-bounce rounded-full bg-accent/70"></span>
        </div>
      </div>
    </div>

    <form class="mt-5 flex gap-2 border-t border-line pt-5" @submit.prevent="submit()">
      <input
        ref="inputRef"
        v-model="inputValue"
        type="text"
        placeholder="Ask Kashish something..."
        aria-label="Your question"
        class="min-h-12 flex-1 rounded-lg border border-line-strong bg-bg px-4 text-fg transition placeholder:text-fg-muted focus:border-accent focus:outline-none"
      />
      <button type="submit" :disabled="loading || !inputValue.trim()" class="btn-primary">
        Send
      </button>
    </form>
  </div>
</template>
