<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import Feather from './Feather.vue'
import LibraryBackdrop from './LibraryBackdrop.vue'

// open: the feather is sweeping away (App fades the site in underneath)
// enter: the entrance has fully dissolved and can be removed
const emit = defineEmits(['open', 'enter'])

const SESSION_KEY = 'archive-gate-seen'
const FALL_MS = 5200
const OPEN_MS = 1300

const featherRef = ref(null)
const landed = ref(false)
const opening = ref(false)
const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches

let raf = 0
let timer = 0
let rest = { x: 0, y: 0, rot: -24 }

function place(x, y, rot) {
  featherRef.value.style.transform = `translate(${x}px, ${y}px) rotate(${rot}deg)`
}

// Falling-leaf motion: drifts down while swaying like a pendulum, tilting
// into each swing; the sway damps out so it settles gently at the centre.
function fall() {
  const el = featherRef.value
  rest = { x: innerWidth / 2 - el.offsetWidth / 2, y: innerHeight / 2 - el.offsetHeight / 2 - 16, rot: -24 }
  const from = { x: rest.x + 140, y: -el.offsetHeight - 40 }
  if (prefersReducedMotion) {
    place(rest.x, rest.y, rest.rot)
    landed.value = true
    return
  }
  let start
  const step = (now) => {
    start ??= now
    const k = Math.min(1, (now - start) / FALL_MS)
    const ease = 1 - Math.pow(1 - k, 2.2)
    const damp = 1 - Math.pow(k, 3)
    const phase = k * Math.PI * 4.5
    const x = from.x + (rest.x - from.x) * ease + Math.sin(phase) * 80 * damp
    const y = from.y + (rest.y - from.y) * ease - Math.abs(Math.cos(phase)) * 18 * damp
    place(x, y, rest.rot * ease + Math.cos(phase) * 34 * damp)
    if (k < 1) raf = requestAnimationFrame(step)
    else landed.value = true
  }
  raf = requestAnimationFrame(step)
}

onMounted(() => {
  document.documentElement.style.overflow = 'hidden'
  fall()
  featherRef.value?.focus({ preventScroll: true, focusVisible: false })
})

onBeforeUnmount(() => {
  cancelAnimationFrame(raf)
  clearTimeout(timer)
  document.documentElement.style.overflow = ''
})

function enter() {
  if (opening.value) return
  sessionStorage.setItem(SESSION_KEY, '1')
  cancelAnimationFrame(raf)
  opening.value = true
  emit('open')
  timer = setTimeout(() => emit('enter'), prefersReducedMotion ? 0 : OPEN_MS)
}
</script>

<template>
  <div class="gate night fixed inset-0 z-100" :class="{ 'is-opening': opening }" role="dialog" aria-modal="true" aria-label="Welcome">
    <LibraryBackdrop />
    <div class="gate__beam" aria-hidden="true"></div>

    <button
      ref="featherRef"
      type="button"
      class="gate__feather"
      :class="{ 'is-landed': landed && !opening }"
      aria-label="Enter Kashish Gupta's portfolio"
      @click="enter"
    >
      <Feather />
    </button>

    <p class="gate__hint" :class="{ 'is-visible': landed }">Touch the feather to enter</p>
    <button type="button" class="gate__skip" @click="enter">Skip</button>
  </div>
</template>

<style scoped>
.gate {
  overflow: hidden;
  transition: opacity 0.6s var(--ease-standard) 0.55s;
}

/* The hero below shows the identical backdrop, so fading the gate out
   leaves the room unchanged; only the feather and hint leave. */
.gate.is-opening {
  opacity: 0;
  pointer-events: none;
}

.gate__beam {
  position: absolute;
  left: 50%;
  top: -10%;
  width: 46vw;
  height: 120%;
  translate: -50% 0;
  background: radial-gradient(ellipse 50% 60% at 50% 55%, rgb(236 222 190 / 0.1), transparent 70%);
  pointer-events: none;
}

.gate__feather {
  position: absolute;
  left: 0;
  top: 0;
  width: 104px;
  height: 300px;
  padding: 0;
  border: 0;
  background: none;
  cursor: pointer;
  transform: translate(-200px, -400px);
  transform-origin: 50% 30%;
  filter: drop-shadow(0 18px 22px rgb(0 0 0 / 0.55));
  will-change: transform;
}

.gate__feather :deep(svg) {
  display: block;
  width: 100%;
  height: 100%;
  overflow: visible;
}

.gate__feather:focus-visible {
  outline: 1px solid var(--accent);
  outline-offset: 12px;
  border-radius: 48px;
}

.gate__feather.is-landed {
  animation: glow 3.2s ease-in-out infinite;
}

@keyframes glow {
  50% {
    filter: drop-shadow(0 18px 22px rgb(0 0 0 / 0.55)) drop-shadow(0 0 18px rgb(232 214 170 / 0.35));
  }
}

/* On enter the feather sweeps up past the viewer, opening the way. */
.is-opening .gate__feather {
  transform: translate(calc(50vw - 52px), -30vh) scale(5) rotate(-60deg) !important;
  opacity: 0;
  filter: blur(6px);
  transition: transform 1.2s var(--ease-standard), opacity 0.8s ease 0.25s, filter 1s ease;
}

.gate__hint {
  position: absolute;
  left: 50%;
  bottom: 13vh;
  translate: -50% 0;
  margin: 0;
  font-size: 0.75rem;
  font-weight: 500;
  letter-spacing: 0.24em;
  text-transform: uppercase;
  white-space: nowrap;
  color: var(--fg-muted);
  opacity: 0;
  transition: opacity 0.8s var(--ease-standard);
  pointer-events: none;
}

.gate__hint.is-visible {
  opacity: 1;
}

.gate__skip {
  position: absolute;
  top: 1.5rem;
  right: 1.75rem;
  min-height: 2.75rem;
  padding: 0 0.5rem;
  border: 0;
  background: none;
  color: var(--fg-muted);
  font-size: 0.875rem;
  text-decoration: underline;
  text-decoration-color: var(--line-strong);
  text-underline-offset: 4px;
  cursor: pointer;
  transition: color 0.2s var(--ease-standard);
}

.gate__skip:hover {
  color: var(--accent);
}

.is-opening .gate__hint,
.is-opening .gate__skip {
  opacity: 0;
  transition-duration: 0.25s;
}

@media (max-width: 640px) {
  .gate__feather {
    width: 84px;
    height: 242px;
  }
}
</style>
