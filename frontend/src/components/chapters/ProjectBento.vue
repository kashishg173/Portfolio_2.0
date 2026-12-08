<script setup>
import { ref, computed, onMounted, onBeforeUnmount, watch } from 'vue'
import ProjectCard from './ProjectCard.vue'

// Rotating bento: every project circles through three slots
// (bottom-right → top-right → large → out) while the next one enters.
const props = defineProps({ projects: { type: Array, required: true } })
const emit = defineEmits(['view-all'])

const ROTATE_MS = 4500
const GAP = 20

const root = ref(null)
const head = ref(0)
const box = ref({ w: 0, h: 0 })
const paused = ref(false)
const inView = ref(true)
const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches

const n = computed(() => props.projects.length)
const canRotate = computed(() => n.value > 1)

// Slot rectangles for the current container width.
const slots = computed(() => {
  const W = box.value.w
  if (!W) return []
  if (W < 768) {
    // mobile: large on top, two small side by side underneath
    const bigH = Math.round(W * 1.1)
    const sw = (W - GAP) / 2
    const sh = Math.round(sw * 1.15)
    return [
      { left: 0, top: 0, width: W, height: bigH },
      { left: 0, top: bigH + GAP, width: sw, height: sh },
      { left: sw + GAP, top: bigH + GAP, width: sw, height: sh },
    ]
  }
  const H = Math.round(Math.min(640, Math.max(500, W * 0.46)))
  const bw = ((W - GAP) * 2) / 3
  const sw = W - GAP - bw
  if (n.value === 1) return [{ left: 0, top: 0, width: W, height: H }]
  if (n.value === 2) return [{ left: 0, top: 0, width: bw, height: H }, { left: bw + GAP, top: 0, width: sw, height: H }]
  const sh = (H - GAP) / 2
  return [
    { left: 0, top: 0, width: bw, height: H },
    { left: bw + GAP, top: 0, width: sw, height: sh },
    { left: bw + GAP, top: sh + GAP, width: sw, height: sh },
  ]
})

const height = computed(() => {
  const s = slots.value
  return s.length ? Math.max(...s.map((r) => r.top + r.height)) : 0
})

// Position (0 = large) of each project in the rotation.
function styleFor(i) {
  const s = slots.value
  if (!s.length) return {}
  const pos = (i - head.value + n.value) % n.value
  const visible = pos < s.length
  let rect = s[Math.min(pos, s.length - 1)]
  if (!visible) {
    // the one that just left drifts out to the left; the queue waits below
    rect = pos === n.value - 1 ? { ...s[0], left: -s[0].width * 0.2 } : { ...s[s.length - 1], top: height.value + GAP }
  }
  return {
    left: `${rect.left}px`,
    top: `${rect.top}px`,
    width: `${rect.width}px`,
    height: `${rect.height}px`,
    opacity: visible ? 1 : 0,
    zIndex: visible ? 3 - pos : 0,
    pointerEvents: visible ? 'auto' : 'none',
    visibility: visible ? 'visible' : 'hidden',
  }
}

const isLead = (i) => (i - head.value + n.value) % n.value === 0
const go = (d) => (head.value = (head.value + d + n.value) % n.value)

let ro
let io
let timer
onMounted(() => {
  ro = new ResizeObserver(([e]) => (box.value = { w: e.contentRect.width, h: e.contentRect.height }))
  ro.observe(root.value)
  io = new IntersectionObserver(([e]) => (inView.value = e.isIntersecting), { threshold: 0.2 })
  io.observe(root.value)
  if (!prefersReducedMotion) {
    timer = setInterval(() => {
      if (canRotate.value && !paused.value && inView.value && !document.hidden) go(1)
    }, ROTATE_MS)
  }
})
onBeforeUnmount(() => {
  ro?.disconnect()
  io?.disconnect()
  clearInterval(timer)
})
watch(n, () => (head.value = 0))
</script>

<template>
  <div>
    <div
      ref="root"
      class="bento"
      :style="{ height: `${height}px` }"
      role="region"
      aria-roledescription="carousel"
      aria-label="Projects"
      @mouseenter="paused = true"
      @mouseleave="paused = false"
      @focusin="paused = true"
      @focusout="paused = false"
    >
      <div v-for="(project, i) in projects" :key="project.id" class="bento__slot" :style="styleFor(i)" :aria-hidden="styleFor(i).visibility === 'hidden'">
        <ProjectCard :project="project" :lead="isLead(i)" />
      </div>
    </div>

    <div class="mt-6 flex flex-wrap items-center justify-between gap-4">
      <div v-if="canRotate" class="flex items-center gap-3">
        <button type="button" class="bento__arrow" aria-label="Previous project" @click="go(-1)">&larr;</button>
        <div class="flex gap-1.5" aria-hidden="true">
          <span v-for="(p, i) in projects" :key="p.id" class="bento__dot" :class="{ 'is-on': i === head }"></span>
        </div>
        <button type="button" class="bento__arrow" aria-label="Next project" @click="go(1)">&rarr;</button>
      </div>
      <span v-else></span>
      <button type="button" class="btn-secondary" @click="emit('view-all')">
        View all {{ projects.length }} projects <span aria-hidden="true">&rarr;</span>
      </button>
    </div>
  </div>
</template>

<style scoped>
.bento {
  position: relative;
}

.bento__slot {
  position: absolute;
  transition:
    left 0.9s var(--ease-standard),
    top 0.9s var(--ease-standard),
    width 0.9s var(--ease-standard),
    height 0.9s var(--ease-standard),
    opacity 0.7s var(--ease-standard),
    visibility 0s linear 0.7s;
}

.bento__slot[aria-hidden='false'] {
  transition-delay: 0s;
}

.bento__arrow {
  display: grid;
  place-items: center;
  width: 2.75rem;
  height: 2.75rem;
  border-radius: 50%;
  border: 1px solid var(--line-strong);
  color: var(--fg);
  transition: border-color 0.2s var(--ease-standard), color 0.2s var(--ease-standard);
}

.bento__arrow:hover {
  border-color: var(--accent);
  color: var(--accent);
}

.bento__dot {
  width: 6px;
  height: 6px;
  border-radius: 99px;
  background: rgb(201 166 107 / 0.3);
  transition: width 0.3s var(--ease-standard), background-color 0.3s var(--ease-standard);
}

.bento__dot.is-on {
  width: 22px;
  background: var(--accent);
}
</style>
