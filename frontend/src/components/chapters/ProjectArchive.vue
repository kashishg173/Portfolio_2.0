<script setup>
import { ref, computed, watch, nextTick, onBeforeUnmount } from 'vue'
import ProjectCard from './ProjectCard.vue'
import { projectCategories } from '../../data/profile'

// "View all" — every project in a filterable grid, over the page.
const props = defineProps({
  open: Boolean,
  projects: { type: Array, required: true },
})
const emit = defineEmits(['close'])

const filter = ref('All')
const closeRef = ref(null)
let returnFocus = null

const categoryOf = (p) => projectCategories[p.slug] || 'Other'
const categories = computed(() => ['All', ...new Set(props.projects.map(categoryOf))])
const shown = computed(() => (filter.value === 'All' ? props.projects : props.projects.filter((p) => categoryOf(p) === filter.value)))

const onKey = (e) => e.key === 'Escape' && emit('close')

watch(
  () => props.open,
  async (open) => {
    if (open) {
      returnFocus = document.activeElement
      filter.value = 'All'
      document.documentElement.style.overflow = 'hidden'
      window.addEventListener('keydown', onKey)
      await nextTick()
      closeRef.value?.focus()
    } else {
      document.documentElement.style.overflow = ''
      window.removeEventListener('keydown', onKey)
      returnFocus?.focus?.()
    }
  },
)
onBeforeUnmount(() => {
  document.documentElement.style.overflow = ''
  window.removeEventListener('keydown', onKey)
})
</script>

<template>
  <Teleport to="body">
    <Transition name="archive">
      <div v-if="open" class="archive night" role="dialog" aria-modal="true" aria-labelledby="archive-title">
        <div class="container-page py-16 md:py-20">
          <div class="flex items-start justify-between gap-6">
            <div>
              <p class="eyebrow"><span aria-hidden="true">&#10022;</span> The Archive</p>
              <h2 id="archive-title" class="heading-2 mt-3">All projects</h2>
            </div>
            <button ref="closeRef" type="button" class="archive__close" aria-label="Close" @click="emit('close')">&times;</button>
          </div>

          <div v-if="categories.length > 2" class="mt-8 flex flex-wrap gap-2" role="group" aria-label="Filter by category">
            <button
              v-for="c in categories"
              :key="c"
              type="button"
              class="archive__filter"
              :class="{ 'is-on': c === filter }"
              :aria-pressed="c === filter"
              @click="filter = c"
            >
              {{ c }}
            </button>
          </div>

          <div class="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            <div v-for="(p, i) in shown" :key="p.id" class="archive__item" :style="{ '--i': i }">
              <ProjectCard :project="p" />
            </div>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.archive {
  position: fixed;
  inset: 0;
  z-index: 60;
  overflow-y: auto;
  background: rgb(12 19 26 / 0.97);
  backdrop-filter: blur(6px);
}

.archive__close {
  display: grid;
  place-items: center;
  flex: none;
  width: 3rem;
  height: 3rem;
  border-radius: 50%;
  border: 1px solid var(--line-strong);
  color: var(--fg);
  font-size: 1.5rem;
  line-height: 1;
  transition: border-color 0.2s var(--ease-standard), color 0.2s var(--ease-standard);
}

.archive__close:hover {
  border-color: var(--accent);
  color: var(--accent);
}

.archive__filter {
  min-height: 2.75rem;
  padding: 0 1rem;
  border-radius: 999px;
  border: 1px solid var(--line-strong);
  color: var(--fg-body);
  font-size: 0.875rem;
  font-weight: 500;
  transition: background-color 0.2s var(--ease-standard), color 0.2s var(--ease-standard), border-color 0.2s var(--ease-standard);
}

.archive__filter.is-on {
  background: var(--accent);
  border-color: var(--accent);
  color: #101820;
}

.archive__item {
  height: 340px;
  animation: var(--animate-fade-up);
  animation-delay: calc(var(--i) * 50ms);
}

.archive-enter-active,
.archive-leave-active {
  transition: opacity 0.3s var(--ease-standard);
}

.archive-enter-from,
.archive-leave-to {
  opacity: 0;
}
</style>
