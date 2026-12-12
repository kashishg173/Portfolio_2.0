<script setup>
import ChapterHeading from './ChapterHeading.vue'
import { story, contactLinks, toolkit } from '../../data/profile'
</script>

<template>
  <section id="story" class="section tone-1">
    <div class="container-page grid items-start gap-12 lg:grid-cols-[1.15fr_1fr] lg:gap-20">
      <div v-reveal>
        <ChapterHeading numeral="I" label="The Story" title="A little about me." />
        <p class="prose-width lead mt-6">{{ story.intro }}</p>
        <a :href="contactLinks.resume" target="_blank" rel="noopener" class="link mt-8 inline-flex min-h-11 items-center gap-1.5">
          View my résumé <span aria-hidden="true">&#8599;</span>
        </a>

        <!-- toolkit: a quiet list instead of a skills wall; each project shows its own stack -->
        <dl class="toolkit mt-12">
          <div v-for="t in toolkit" :key="t.area" class="toolkit__row">
            <dt class="toolkit__area">{{ t.area }}</dt>
            <dd>{{ t.items }}</dd>
          </div>
        </dl>
      </div>

      <div v-reveal="2" class="day card p-8 lg:mt-14 xl:p-10">
        <p class="eyebrow">The Journey</p>
        <ol class="journey mt-7 space-y-8">
          <li v-for="step in story.journey" :key="step.title" class="relative pl-8">
            <span class="journey__marker" aria-hidden="true"></span>
            <p class="journey__when">{{ step.when }}</p>
            <h3 class="heading-3 mt-1.5">{{ step.title }}</h3>
            <p class="journey__org">{{ step.org }}</p>
            <p v-if="step.detail" class="mt-2 max-w-[52ch] text-[0.9375rem]">{{ step.detail }}</p>
            <ul v-if="step.tags?.length" class="mt-3 flex flex-wrap gap-2" aria-label="Details">
              <li v-for="tag in step.tags" :key="tag" class="journey__tag">{{ tag }}</li>
            </ul>
          </li>
        </ol>
      </div>
    </div>
  </section>
</template>

<style scoped>
.toolkit {
  max-width: 40rem;
  border-top: 1px solid var(--line);
}

.toolkit__row {
  display: grid;
  grid-template-columns: 7.5rem 1fr;
  gap: 1rem;
  padding: 0.8rem 0;
  border-bottom: 1px solid var(--line);
  font-size: 0.9375rem;
}

.toolkit__area {
  padding-top: 0.15rem;
  font-size: 0.6875rem;
  font-weight: 600;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--accent);
}

.journey {
  position: relative;
}

/* hairline joining the markers */
.journey::before {
  content: '';
  position: absolute;
  left: 5px;
  top: 0.6rem;
  bottom: 0.6rem;
  width: 1px;
  background: var(--line-strong);
}

.journey__when {
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--accent);
}

.journey__org {
  margin-top: 0.15rem;
  font-family: 'Cormorant Garamond', serif;
  font-style: italic;
  font-size: 1.15rem;
  color: var(--fg-muted);
}

.journey__tag {
  padding: 0.15rem 0.65rem;
  border: 1px solid var(--line-strong);
  border-radius: 999px;
  font-size: 0.78rem;
  color: var(--fg);
}

.journey__marker {
  position: absolute;
  left: 0;
  top: 0.35rem;
  width: 11px;
  height: 11px;
  rotate: 45deg;
  border: 1px solid var(--accent);
  background: var(--surface);
}
</style>
