<template>
  <FeatherGate v-if="phase !== 'done'" @open="phase = 'opening'" @enter="phase = 'done'" />

  <div class="night flex min-h-screen flex-col" :inert="phase === 'gate'">
    <SiteHeader />

    <main class="flex-1">
      <RouterView v-slot="{ Component }">
        <Transition name="page" mode="out-in">
          <component :is="Component" />
        </Transition>
      </RouterView>
    </main>

    <footer class="night border-t border-line">
      <div class="container-page flex flex-col items-center justify-between gap-2 py-8 text-sm text-fg-muted sm:flex-row">
        <p>&copy; {{ year }} Kashish Gupta</p>
        <p class="font-display italic">AI Engineer · Full-Stack Developer</p>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref, provide } from 'vue'
import { RouterView } from 'vue-router'
import FeatherGate from './components/FeatherGate.vue'
import SiteHeader from './components/SiteHeader.vue'

// gate: entrance showing over the (inert) site · opening: entrance dissolving · done
const phase = ref(sessionStorage.getItem('archive-gate-seen') ? 'done' : 'gate')
const year = new Date().getFullYear()

// The hero holds its entrance animation until the gate starts opening.
provide('introPhase', phase)
</script>

