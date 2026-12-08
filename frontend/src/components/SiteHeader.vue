<script setup>
import { ref, onMounted, onBeforeUnmount, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'

const links = [
  { label: 'Story', to: { path: '/', hash: '#story' } },
  { label: 'Work', to: { path: '/', hash: '#work' } },
  { label: 'Honours', to: { path: '/', hash: '#honours' } },
  { label: 'AI Lab', to: { path: '/ai-lab' } },
  { label: 'Contact', to: { path: '/', hash: '#contact' } },
]

const route = useRoute()
const scrolled = ref(false)
const menuOpen = ref(false)

const onScroll = () => {
  scrolled.value = window.scrollY > 24
}
onMounted(() => {
  onScroll()
  window.addEventListener('scroll', onScroll, { passive: true })
})
onBeforeUnmount(() => window.removeEventListener('scroll', onScroll))
watch(() => route.fullPath, () => (menuOpen.value = false))

const isActive = (link) => (link.to.hash ? route.path === '/' && route.hash === link.to.hash : route.path.startsWith(link.to.path))
</script>

<template>
  <header class="header night fixed inset-x-0 top-0 z-40" :class="{ 'is-solid': scrolled || menuOpen || route.path !== '/' }">
    <div class="container-page flex h-16 items-center justify-between md:h-18">
      <RouterLink to="/" class="group flex items-center gap-3" aria-label="Kashish Gupta — home">
        <!-- the quill from the entrance, as a thin gold line mark -->
        <svg class="quill h-10 w-7 text-accent" viewBox="0 0 22 34" fill="none" stroke="currentColor" stroke-width="1.1" stroke-linecap="round" aria-hidden="true">
          <path d="M3 33 C 7 22, 12 12, 20 1" />
          <path d="M20 1 C 13 4, 8 11, 6 20 M20 1 C 19 8, 15 15, 9 22 M8 13 l-3 2 M10 9 l-3 1.5 M12 16 l3 -1 M14 11 l3 -1" />
        </svg>
      </RouterLink>

      <nav class="hidden items-center gap-8 md:flex" aria-label="Primary">
        <RouterLink
          v-for="link in links"
          :key="link.label"
          :to="link.to"
          class="nav-link text-sm"
          :class="{ 'is-active': isActive(link) }"
        >
          {{ link.label }}
        </RouterLink>
      </nav>

      <button
        type="button"
        class="flex h-11 w-11 items-center justify-center rounded-lg border border-line text-fg md:hidden"
        :aria-expanded="menuOpen"
        aria-controls="mobile-menu"
        aria-label="Menu"
        @click="menuOpen = !menuOpen"
      >
        <svg viewBox="0 0 24 24" class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round">
          <path v-if="!menuOpen" d="M4 7h16M4 12h16M4 17h16" />
          <path v-else d="M6 6l12 12M18 6L6 18" />
        </svg>
      </button>
    </div>

    <Transition
      enter-active-class="transition duration-200"
      leave-active-class="transition duration-150"
      enter-from-class="opacity-0 -translate-y-2"
      leave-to-class="opacity-0 -translate-y-2"
    >
      <nav v-if="menuOpen" id="mobile-menu" class="container-page border-t border-line pt-2 pb-5 md:hidden" aria-label="Mobile">
        <RouterLink
          v-for="link in links"
          :key="link.label"
          :to="link.to"
          class="flex min-h-12 items-center border-b border-line font-display text-lg text-fg"
        >
          {{ link.label }}
        </RouterLink>
      </nav>
    </Transition>
  </header>
</template>

<style scoped>
.header {
  background: transparent;
  border-bottom: 1px solid transparent;
  transition: background-color 0.25s var(--ease-standard), border-color 0.25s var(--ease-standard);
}

.header.is-solid {
  background: rgb(16 24 32 / 0.97);
  border-bottom-color: var(--line);
  backdrop-filter: blur(14px);
}

.quill {
  transition: transform 0.4s var(--ease-standard);
  transform-origin: 15% 95%;
}

.group:hover .quill {
  transform: rotate(-8deg);
}

.nav-link {
  position: relative;
  display: inline-flex;
  align-items: center;
  min-height: 2.75rem;
  color: var(--fg-body);
  font-weight: 500;
  transition: color 0.2s var(--ease-standard);
}

.nav-link::after {
  content: '';
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0.45rem;
  height: 1px;
  background: var(--accent);
  transform: scaleX(0);
  transition: transform 0.25s var(--ease-standard);
}

.nav-link:hover,
.nav-link.is-active {
  color: var(--accent);
}

.nav-link:hover::after,
.nav-link.is-active::after {
  transform: scaleX(1);
}
</style>
