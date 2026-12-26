<script setup>
import { inject, computed } from 'vue'
import { RouterLink } from 'vue-router'
import LibraryBackdrop from '../LibraryBackdrop.vue'
import HeroAsk from '../HeroAsk.vue'
import map from '../../assets/intro/parchment-map.webp'

// Hold the entrance animation while the feather gate is still showing.
const introPhase = inject('introPhase', null)
const waiting = computed(() => introPhase?.value === 'gate')
</script>

<template>
  <section class="hero night relative flex min-h-[100svh] flex-col overflow-hidden" :class="{ 'is-waiting': waiting }">
    <LibraryBackdrop />
    <div class="hero__readability" aria-hidden="true"></div>

    <div class="container-page relative flex flex-1 items-center pt-28 pb-10">
      <div class="max-w-5xl">
        <!-- statement first: name as engraved capitals, the value line is the headline -->
        <p class="hero__who animate-fade-up">Kashish<span aria-hidden="true"> · </span><span class="sr-only"> </span>Gupta</p>
        <p class="eyebrow mt-4 animate-fade-up" style="animation-delay: 60ms">AI Engineer · Full-Stack Developer</p>
        <h1 class="hero__headline mt-6 animate-fade-up" style="animation-delay: 140ms">
          Building <em>intelligent</em> things for the real world.
        </h1>
        <p class="prose-width lead mt-7 text-fg-body animate-fade-up" style="animation-delay: 220ms">
          I turn complex problems into thoughtful, reliable software: from AI-powered products to scalable applications.
        </p>
        <div class="mt-10 flex flex-wrap gap-3 animate-fade-up" style="animation-delay: 300ms">
          <RouterLink :to="{ path: '/', hash: '#work' }" class="btn-primary">Explore My Work <span aria-hidden="true">&rarr;</span></RouterLink>
          <RouterLink :to="{ path: '/', hash: '#story' }" class="btn-secondary">My Story</RouterLink>
        </div>
        <div class="mt-8 animate-fade-up" style="animation-delay: 380ms">
          <HeroAsk />
        </div>
      </div>
    </div>

    <!-- journey map: a slim supporting band linking down to the work -->
    <div class="container-page relative pb-12 animate-fade-up" style="animation-delay: 460ms">
      <RouterLink :to="{ path: '/', hash: '#work' }" class="journey" aria-label="The map of my journey: jump to my work">
        <span class="journey__map" :style="{ backgroundImage: `url(${map})` }" aria-hidden="true"></span>
        <span class="journey__label"><span aria-hidden="true">&#10022;</span> The Map of My Journey</span>
        <span class="journey__caption">Every project marks another destination <span aria-hidden="true">&rarr;</span></span>
      </RouterLink>
    </div>
  </section>
</template>

<style scoped>
/* text side darker; library still visible on the right */
.hero__readability {
  position: absolute;
  inset: 0;
  background: linear-gradient(90deg, rgb(16 24 32 / 0.82) 0%, rgb(16 24 32 / 0.55) 45%, transparent 80%);
}

.hero__who {
  font-family: 'Cinzel', var(--font-display);
  font-weight: 500;
  font-size: clamp(1rem, 0.8rem + 0.6vw, 1.5rem);
  letter-spacing: 0.26em;
  text-transform: uppercase;
  color: var(--fg);
}

.hero__who span[aria-hidden] {
  color: var(--accent);
  padding: 0 0.15em;
}

.hero__headline {
  font-family: 'Cormorant Garamond', var(--font-display);
  font-weight: 400;
  font-size: clamp(2.75rem, 5.6vw, 6.5rem);
  line-height: 1.04;
  letter-spacing: -0.01em;
}

.hero__headline em {
  font-style: italic;
  color: var(--accent);
}

.is-waiting .animate-fade-up {
  animation-play-state: paused;
}

.journey {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  height: 112px;
  padding: 0 1.5rem;
  border-radius: 12px;
  border: 1px solid var(--line-strong);
  overflow: hidden;
  isolation: isolate;
  transition: border-color 0.25s var(--ease-standard), transform 0.25s var(--ease-standard);
}

.journey:hover {
  border-color: var(--accent);
  transform: translateY(-2px);
}

.journey__map {
  position: absolute;
  inset: 0;
  z-index: -1;
  background-size: 125% auto;
  background-position: 50% 64%;
  filter: sepia(0.15) brightness(0.92);
  transition: background-position 6s var(--ease-standard);
}

.journey:hover .journey__map {
  background-position: 46% 64%;
}

/* fade the map's edges into the night so it sits in the hero */
.journey::after {
  content: '';
  position: absolute;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  background: linear-gradient(90deg, rgb(16 24 32 / 0.92) 0%, rgb(16 24 32 / 0.55) 26%, transparent 46%, transparent 54%, rgb(16 24 32 / 0.55) 74%, rgb(16 24 32 / 0.92) 100%);
}

.journey__label,
.journey__caption {
  position: relative;
  z-index: 1;
  font-size: 0.875rem;
  font-weight: 500;
}

.journey__label {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  color: var(--accent);
  letter-spacing: 0.04em;
}

.journey__caption {
  color: var(--fg);
}

@media (max-width: 640px) {
  .journey {
    height: 88px;
  }

  .journey__caption {
    display: none;
  }
}
</style>
