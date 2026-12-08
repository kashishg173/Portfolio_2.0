// v-reveal: fade/rise elements in once as they scroll into view.
// v-spotlight: feed the pointer position to .gilded cards (--x / --y).

const prefersReducedMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches

let observer
function getObserver() {
  observer ??= new IntersectionObserver(
    (entries) => {
      for (const e of entries) {
        if (e.isIntersecting) {
          e.target.classList.add('is-visible')
          observer.unobserve(e.target)
        }
      }
    },
    { rootMargin: '0px 0px -8% 0px', threshold: 0.12 },
  )
  return observer
}

export const reveal = {
  mounted(el, binding) {
    el.classList.add('reveal')
    if (binding.value != null) el.style.setProperty('--i', binding.value)
    if (prefersReducedMotion() || !('IntersectionObserver' in window)) {
      el.classList.add('is-visible')
      return
    }
    getObserver().observe(el)
  },
  unmounted(el) {
    observer?.unobserve(el)
  },
}

export const spotlight = {
  mounted(el) {
    if (!window.matchMedia('(hover: hover)').matches) return
    el._spot = (e) => {
      const r = el.getBoundingClientRect()
      el.style.setProperty('--x', `${e.clientX - r.left}px`)
      el.style.setProperty('--y', `${e.clientY - r.top}px`)
    }
    el.addEventListener('pointermove', el._spot)
  },
  unmounted(el) {
    if (el._spot) el.removeEventListener('pointermove', el._spot)
  },
}
