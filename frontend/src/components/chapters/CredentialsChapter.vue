<script setup>
import ChapterHeading from './ChapterHeading.vue'
import { certifications } from '../../data/profile'
</script>

<template>
  <section id="credentials" class="section tone-1">
    <div class="container-page">
      <div v-reveal>
        <ChapterHeading numeral="IV" label="Credentials" title="Sealed & verified." />
      </div>

      <ul class="mt-12 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        <li v-for="(c, i) in certifications" :key="c.name" v-reveal="i % 3" class="credential">
          <p class="credential__kicker">Credential</p>
          <h3 class="credential__name">{{ c.name }}</h3>
          <p class="credential__issuer">{{ c.issuer }}</p>
          <a :href="c.url" target="_blank" rel="noopener" class="credential__verify">
            Verify <span aria-hidden="true">&#8599;</span><span class="sr-only"> {{ c.name }}</span>
          </a>
          <span class="credential__seal" :class="{ 'is-gold': c.featured }" aria-hidden="true">{{ c.seal }}</span>
        </li>
      </ul>
    </div>
  </section>
</template>

<style scoped>
/* a small parchment certificate with an engraved double rule and a wax seal */
.credential {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 1.9rem 1.5rem 1.4rem;
  border-radius: 4px;
  text-align: center;
  color: #5c5446;
  background: #fbf8f1;
  box-shadow:
    0 18px 34px -16px rgb(0 0 0 / 0.9),
    inset 0 0 0 6px #fbf8f1,
    inset 0 0 0 7px rgb(124 94 38 / 0.35);
}

.credential.is-visible {
  transition-property: opacity, translate, transform;
  transition-duration: 0.6s, 0.6s, 0.3s;
  transition-delay: calc(var(--i, 0) * 70ms), calc(var(--i, 0) * 70ms), 0s;
}

@media (hover: hover) {
  .credential:hover {
    transform: translateY(-4px) rotate(-0.4deg);
  }
}

.credential__kicker {
  font-size: 0.6875rem;
  font-weight: 600;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: #7c5e26;
}

.credential__name {
  margin-top: 0.6rem;
  font-size: clamp(1.125rem, 1rem + 0.3vw, 1.3125rem);
  line-height: 1.25;
  color: #1e1b16;
}

.credential__issuer {
  margin-top: 0.4rem;
  font-family: var(--font-display);
  font-style: italic;
  font-size: 0.9375rem;
}

.credential__verify {
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
  min-height: 2.75rem;
  margin-top: 0.5rem;
  font-size: 0.875rem;
  font-weight: 600;
  color: #7c5e26;
}

.credential__verify::after {
  /* whole certificate is clickable */
  content: '';
  position: absolute;
  inset: 0;
}

.credential__verify:hover {
  color: #634a1c;
}

.credential__verify:focus-visible {
  outline: none;
}

.credential:has(.credential__verify:focus-visible) {
  outline: 2px solid var(--accent);
  outline-offset: 4px;
}

.credential__seal {
  position: absolute;
  right: 1rem;
  bottom: -1rem;
  display: grid;
  place-items: center;
  width: 3rem;
  height: 3rem;
  border-radius: 50%;
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 0.02em;
  color: #f5e9d0;
  background: radial-gradient(circle at 35% 30%, #a8433a, #6e2420 55%, #4a1513);
  box-shadow: 0 6px 12px rgb(0 0 0 / 0.5), inset 0 -2px 4px rgb(0 0 0 / 0.35);
}

.credential__seal.is-gold {
  color: #2b1d12;
  background: radial-gradient(circle at 35% 30%, #f0d9a4, #c9a66b 55%, #8a6a36);
}
</style>
