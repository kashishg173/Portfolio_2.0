<script setup>
import { ref, onMounted } from 'vue'
import ChapterHeading from './ChapterHeading.vue'
import ProjectBento from './ProjectBento.vue'
import ProjectArchive from './ProjectArchive.vue'
import { listProjects } from '../../lib/api'

const projects = ref([])
const loading = ref(true)
const loadError = ref(false)
const archiveOpen = ref(false)

onMounted(async () => {
  try {
    // featured first, so the lead slot opens on a flagship project
    const all = await listProjects()
    projects.value = [...all.filter((p) => p.is_featured), ...all.filter((p) => !p.is_featured)]
  } catch (e) {
    loadError.value = true
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <section id="work" class="section tone-2">
    <div class="container-page">
      <div v-reveal>
        <ChapterHeading numeral="II" label="Selected Inventions" title="Things I've brought to life." />
      </div>

      <div v-if="loading" class="mt-12 grid gap-5 md:grid-cols-[2fr_1fr]" aria-busy="true" aria-label="Loading projects">
        <div class="gilded h-[32rem] animate-pulse opacity-60"></div>
        <div class="grid gap-5">
          <div class="gilded animate-pulse opacity-60"></div>
          <div class="gilded animate-pulse opacity-60"></div>
        </div>
      </div>

      <p v-else-if="loadError" class="mt-12 text-fg-muted">Couldn't load projects right now.</p>

      <div v-else v-reveal class="mt-12">
        <ProjectBento :projects="projects" @view-all="archiveOpen = true" />
      </div>
    </div>

    <ProjectArchive :open="archiveOpen" :projects="projects" @close="archiveOpen = false" />
  </section>
</template>
