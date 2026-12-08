<script setup>
import LibraryBackdrop from '../components/LibraryBackdrop.vue'
import AskKashish from '../components/AskKashish.vue'

const upcomingDemos = [
  {
    title: 'RAG Retrieval Comparison',
    description: 'Side-by-side comparison of baseline vector retrieval vs. an improved retrieval strategy, with real metrics.',
  },
  {
    title: 'Agent Tool-Use Game',
    description: '"Find a project matching this requirement" — a small agent that uses a project-search tool to answer.',
  },
  {
    title: 'Safety / Prompt-Injection Demo',
    description: 'A live, visible demonstration of a prompt-injection attempt being detected and blocked.',
  },
]
</script>

<template>
  <div>
    <header class="page-hero tone-3 pt-32 pb-44 md:pt-40">
      <LibraryBackdrop />
      <div class="page-hero__shade" aria-hidden="true"></div>
      <div class="container-page animate-fade-up">
        <p class="eyebrow"><span aria-hidden="true">&#10022;</span> AI Lab</p>
        <h1 class="mt-4 text-[clamp(2.5rem,6vw,3.75rem)] leading-[1.08]">Ask Kashish.</h1>
        <p class="prose-width lead mt-5">
          Ask Kashish anything about his experience — every answer is grounded in verified portfolio
          facts, with sources shown below the answer.
        </p>
      </div>
    </header>

    <div class="container-page pb-28">
      <div class="day card relative -mt-32 p-6 sm:p-8">
        <AskKashish />
      </div>

      <section class="mt-24">
        <p class="eyebrow">In the workshop</p>
        <h2 class="heading-2 mt-3">More demos — coming soon</h2>
        <div class="mt-8 grid gap-5 sm:grid-cols-3">
          <div v-for="(demo, i) in upcomingDemos" :key="demo.title" v-reveal="i" v-spotlight class="gilded p-6">
            <h3 class="heading-3 relative z-2">{{ demo.title }}</h3>
            <p class="mt-2 text-[0.9375rem] text-fg-muted">{{ demo.description }}</p>
            <span class="chip mt-5">Coming soon</span>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>
