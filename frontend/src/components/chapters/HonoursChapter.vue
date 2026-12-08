<script setup>
import ChapterHeading from './ChapterHeading.vue'
import Laurel from '../Laurel.vue'
import library from '../../assets/library.webp'
import { honours } from '../../data/profile'
</script>

<template>
  <!-- the trophy shelf stands in the library: same photo as the hero, dimmed -->
  <section id="honours" class="honours section relative overflow-hidden">
    <div class="honours__bg" :style="{ backgroundImage: `url(${library})` }" aria-hidden="true"></div>
    <div class="honours__shade" aria-hidden="true"></div>

    <div class="container-page relative">
      <div v-reveal>
        <ChapterHeading numeral="III" label="Recognition" title="Honours & milestones." />
      </div>

      <div class="shelf mt-14">
        <ul class="shelf__row">
          <li v-for="(h, i) in honours" :key="h.title" v-reveal="i" class="plaque">
            <Laurel class="plaque__laurel" />
            <h3 class="plaque__title">{{ h.title }}</h3>
            <p class="plaque__detail">{{ h.detail }}</p>
            <p class="plaque__when">{{ h.when }}</p>
          </li>
        </ul>
        <div class="shelf__board" aria-hidden="true"></div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.honours {
  background: #0e161e;
}

.honours__bg {
  position: absolute;
  inset: -2%;
  background-size: cover;
  background-position: center 45%;
  filter: blur(4px) brightness(0.45) saturate(0.6);
}

.honours__shade {
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, #101820 0%, rgb(16 24 32 / 0.72) 22%, rgb(16 24 32 / 0.72) 78%, #101820 100%);
}

.shelf__row {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 1.25rem;
  align-items: end;
  padding: 0 0.75rem;
}

/* a parchment plaque standing on the shelf */
.plaque {
  display: flex;
  flex-direction: column;
  align-items: center;
  min-height: 15rem;
  padding: 1.75rem 1.25rem 1.4rem;
  border-radius: 6px 6px 3px 3px;
  text-align: center;
  color: #5c5446;
  background: linear-gradient(180deg, #fbf8f1, #efe6d3);
  box-shadow:
    0 18px 30px -14px rgb(0 0 0 / 0.9),
    inset 0 0 0 1px rgb(124 94 38 / 0.25),
    inset 0 0 0 6px #fbf8f1,
    inset 0 0 0 7px rgb(124 94 38 / 0.3);
}

.plaque.is-visible {
  transition-property: opacity, translate, transform;
  transition-duration: 0.6s, 0.6s, 0.3s;
  transition-delay: calc(var(--i, 0) * 70ms), calc(var(--i, 0) * 70ms), 0s;
}

@media (hover: hover) {
  .plaque:hover {
    transform: translateY(-6px);
  }
}

.plaque__laurel {
  width: 2.5rem;
  height: 2.5rem;
  color: #7c5e26;
}

.plaque__title {
  margin-top: 0.75rem;
  font-size: clamp(1.25rem, 1rem + 0.5vw, 1.5rem);
  line-height: 1.15;
  color: #1e1b16;
}

.plaque__detail {
  margin-top: 0.5rem;
  font-size: 0.875rem;
  line-height: 1.45;
}

.plaque__when {
  margin-top: auto;
  padding-top: 0.9rem;
  font-family: var(--font-display);
  font-style: italic;
  font-size: 0.9375rem;
  color: #7c5e26;
}

/* the wooden shelf the plaques stand on */
.shelf__board {
  height: 14px;
  margin-top: -2px;
  border-radius: 2px;
  background: linear-gradient(180deg, #4a3826 0%, #2e2217 55%, #1d150e 100%);
  box-shadow: 0 18px 24px -10px rgb(0 0 0 / 0.85), inset 0 1px 0 rgb(255 220 170 / 0.18);
}

/* phones/tablets: the shelf scrolls sideways, still one shelf */
@media (max-width: 1023px) {
  .shelf {
    overflow-x: auto;
    scroll-snap-type: x mandatory;
    padding-bottom: 0.5rem;
    margin-inline: -1.5rem;
    padding-inline: 1.5rem;
  }

  .shelf__row,
  .shelf__board {
    width: max(100%, 64rem);
  }

  .plaque {
    scroll-snap-align: center;
  }
}
</style>
