<script setup>
import { ref } from 'vue'
import ChapterHeading from './ChapterHeading.vue'
import { contactLinks } from '../../data/profile'

const mailto = `mailto:${contactLinks.email}`
const gmail = `https://mail.google.com/mail/?view=cm&fs=1&to=${encodeURIComponent(contactLinks.email)}`
const copied = ref(false)

const links = [
  { label: 'GitHub', href: contactLinks.github },
  { label: 'LinkedIn', href: contactLinks.linkedin },
  { label: 'Résumé', href: contactLinks.resume },
]

async function copyEmail() {
  try {
    await navigator.clipboard.writeText(contactLinks.email)
    copied.value = true
    setTimeout(() => (copied.value = false), 2000)
  } catch {
    window.location.href = mailto
  }
}
</script>

<template>
  <section id="contact" class="section tone-3">
    <div class="container-page grid items-center gap-16 lg:grid-cols-2">
      <div v-reveal>
        <ChapterHeading
          numeral="V"
          label="Send an Owl"
          title="Let's Connect."
          lede="Have a question, opportunity, or just want to say hi?"
        />

        <div class="mt-10 flex flex-wrap gap-3">
          <a :href="gmail" target="_blank" rel="noopener" class="btn-primary">Send an Owl <span aria-hidden="true">&#8599;</span></a>
          <button type="button" class="btn-secondary" @click="copyEmail">
            <span aria-live="polite">{{ copied ? 'Copied ✓' : 'Copy email' }}</span>
          </button>
        </div>

        <p class="mt-6 text-fg-muted">{{ contactLinks.email }}</p>

        <ul class="mt-8 flex flex-wrap gap-x-8 border-t border-line pt-4">
          <li v-for="link in links" :key="link.label">
            <a :href="link.href" target="_blank" rel="noopener" class="link inline-flex min-h-11 items-center gap-1.5">
              {{ link.label }} <span aria-hidden="true">&#8599;</span>
            </a>
          </li>
        </ul>
      </div>

      <!-- the letter: hovering lifts the flap, clicking starts an email -->
      <a :href="gmail" target="_blank" rel="noopener" class="letter mx-auto" :aria-label="`Email ${contactLinks.email}`">
        <span class="letter__back" aria-hidden="true"></span>
        <span class="letter__card" aria-hidden="true">
          <span class="letter__to">To</span>
          <span class="font-display text-lg italic">Kashish Gupta</span>
        </span>
        <span class="letter__front" aria-hidden="true"></span>
        <span class="letter__flap" aria-hidden="true"></span>
        <span class="letter__seal" aria-hidden="true">KG</span>
      </a>
    </div>
  </section>
</template>

<style scoped>
.letter {
  position: relative;
  display: block;
  width: min(420px, 86vw);
  aspect-ratio: 420 / 270;
  perspective: 1200px;
  transform: rotate(-3deg);
  transition: transform 0.4s var(--ease-standard);
}

.letter:hover {
  transform: rotate(-1deg) translateY(-6px);
}

.letter > span {
  position: absolute;
}

.letter__back {
  inset: 0;
  border-radius: 6px;
  background: linear-gradient(160deg, #ebe2cf, #d8cbb0);
  box-shadow: 0 34px 60px -24px rgb(0 0 0 / 0.85);
}

.letter__card {
  left: 7%;
  right: 7%;
  top: 8%;
  height: 80%;
  z-index: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 7%;
  border-radius: 4px;
  background: #fbf8f1;
  color: #1e1b16;
  box-shadow: 0 4px 12px rgb(0 0 0 / 0.2);
  transition: transform 0.5s var(--ease-standard);
}

.letter__to {
  font-size: 0.6875rem;
  font-weight: 600;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: #7c5e26;
}

.letter__front {
  inset: 0;
  z-index: 2;
  border-radius: 6px;
  background: linear-gradient(160deg, #eee6d4, #d9ccb2);
  clip-path: polygon(0 0, 50% 56%, 100% 0, 100% 100%, 0 100%);
}

.letter__flap {
  left: 0;
  right: 0;
  top: 0;
  height: 58%;
  z-index: 3;
  transform-origin: top center;
  background: linear-gradient(180deg, #e3d7bd, #cfbf9f);
  clip-path: polygon(0 0, 100% 0, 50% 100%);
  transition: transform 0.5s var(--ease-standard);
}

.letter__seal {
  left: 50%;
  top: 56%;
  z-index: 4;
  translate: -50% -50%;
  display: grid;
  place-items: center;
  width: 68px;
  height: 68px;
  border-radius: 50%;
  background: radial-gradient(circle at 35% 30%, #a8433a, #6e2420 55%, #4a1513);
  box-shadow: 0 6px 14px rgb(0 0 0 / 0.5), inset 0 -3px 6px rgb(0 0 0 / 0.35), inset 0 2px 4px rgb(255 180 160 / 0.25);
  color: rgb(255 210 190 / 0.6);
  font-family: var(--font-display);
  font-style: italic;
  font-size: 1.3rem;
  transition: opacity 0.25s var(--ease-standard), transform 0.3s var(--ease-standard);
}

.letter__seal::before {
  content: '';
  position: absolute;
  inset: 7px;
  border-radius: 50%;
  border: 1px dashed rgb(255 200 180 / 0.3);
}

.letter:hover .letter__flap,
.letter:focus-visible .letter__flap {
  transform: rotateX(160deg);
  z-index: 0;
}

.letter:hover .letter__seal,
.letter:focus-visible .letter__seal {
  opacity: 0;
  transform: scale(0.7);
}

.letter:hover .letter__card,
.letter:focus-visible .letter__card {
  transform: translateY(-34%);
}
</style>
