<script setup>
import LibraryBackdrop from '../components/LibraryBackdrop.vue'
import { ref, computed, onMounted } from 'vue'
import { useRoute, RouterLink } from 'vue-router'
import { getProject } from '../lib/api'
import { projectScreenshots, projectVideos, projectInternalDemos, projectQuestions } from '../data/profile'
import { safeUrl } from '../lib/safeUrl'

const route = useRoute()
const project = ref(null)
const notFound = ref(false)

onMounted(async () => {
  try {
    project.value = await getProject(route.params.slug)
  } catch (e) {
    notFound.value = true
  }
})

const title = computed(() => project.value?.name.split(': ')[0])
const descriptor = computed(() => project.value?.name.split(': ')[1] || '')
const screenshot = computed(() => projectScreenshots[route.params.slug])
const video = computed(() => projectVideos[route.params.slug])
const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches
const internalDemo = computed(() => projectInternalDemos[route.params.slug])
const askQuestion = computed(() => projectQuestions[route.params.slug] || `Tell me about the ${title.value} project.`)
</script>

<template>
  <div>
    <header class="page-hero tone-3 pt-32 md:pt-40" :class="screenshot ? 'pb-40 md:pb-48' : 'pb-16'">
      <LibraryBackdrop />
      <div class="page-hero__shade" aria-hidden="true"></div>
      <div class="container-page">
        <RouterLink :to="{ path: '/', hash: '#work' }" class="link inline-flex min-h-11 items-center text-sm">&larr; All projects</RouterLink>

        <p v-if="notFound" class="mt-8 text-fg-muted">Project not found.</p>

        <div v-else-if="project" class="mt-6 animate-fade-up">
          <p v-if="descriptor" class="eyebrow"><span aria-hidden="true">&#10022;</span> {{ descriptor }}</p>
          <h1 class="mt-4 text-[clamp(2.5rem,6vw,3.75rem)] leading-[1.08]">{{ title }}</h1>
          <p class="mt-5 max-w-[75ch] text-xl leading-relaxed">{{ project.summary }}</p>

          <ul class="mt-6 flex flex-wrap gap-1.5" aria-label="Tech stack">
            <li v-for="tech in project.tech_stack" :key="tech" class="chip">{{ tech }}</li>
          </ul>

          <div class="mt-8 flex flex-wrap gap-3">
            <RouterLink v-if="internalDemo" :to="internalDemo" class="btn-primary">Try it live <span aria-hidden="true">&rarr;</span></RouterLink>
            <a v-if="safeUrl(project.demo_url)" :href="safeUrl(project.demo_url)" target="_blank" rel="noopener" class="btn-primary">Live site <span aria-hidden="true">&#8599;</span></a>
            <a v-if="safeUrl(project.github_url)" :href="safeUrl(project.github_url)" target="_blank" rel="noopener" class="btn-secondary">Source code <span aria-hidden="true">&#8599;</span></a>
            <RouterLink v-if="!internalDemo" :to="{ path: '/ai-lab', query: { q: askQuestion, from: 'project-page' } }" class="btn-secondary">Ask about this project <span aria-hidden="true">&rarr;</span></RouterLink>
          </div>
        </div>
      </div>
    </header>

    <div v-if="project" class="container-page pb-28">
      <!-- the screenshot straddles the night band and the page -->
      <figure v-if="screenshot" class="card relative -mt-28 overflow-hidden p-1.5 md:-mt-36">
        <video
          v-if="video && !reduceMotion"
          class="w-full rounded-lg"
          autoplay
          muted
          loop
          playsinline
          :poster="screenshot"
          :aria-label="`${title} in use`"
        >
          <source :src="video.webm" type="video/webm" />
          <source :src="video.mp4" type="video/mp4" />
        </video>
        <img v-else :src="screenshot" :alt="`${title} screenshot`" class="w-full rounded-lg" />
      </figure>

      <div class="mt-16 grid gap-12 lg:gap-16" :class="{ 'lg:grid-cols-2': project.architecture_notes && project.tradeoffs }">
      <section v-if="project.architecture_notes">
        <p class="eyebrow">How it's built</p>
        <h2 class="heading-2 mt-3">Architecture</h2>
        <p class="lead mt-5 whitespace-pre-line">{{ project.architecture_notes }}</p>
      </section>

      <section v-if="project.tradeoffs">
        <p class="eyebrow">Choices made</p>
        <h2 class="heading-2 mt-3">Trade-offs</h2>
        <p class="lead mt-5 whitespace-pre-line">{{ project.tradeoffs }}</p>
      </section>
      </div>
    </div>
  </div>
</template>
