import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', name: 'home', component: () => import('../views/HomeView.vue') },
  { path: '/about', redirect: { path: '/', hash: '#story' } },
  { path: '/projects', redirect: { path: '/', hash: '#work' } },
  // the project was renamed; keep old shared links working
  { path: '/projects/hireme-ai', redirect: '/projects/portfolio-website' },
  { path: '/projects/:slug', name: 'project-detail', component: () => import('../views/ProjectDetailView.vue') },
  { path: '/ai-lab', name: 'ai-lab', component: () => import('../views/AiLabView.vue') },
]

// Page changes use an out-in fade, so a hash target on another page only
// exists once the new view has mounted — wait for it before scrolling.
const PAGE_FADE_MS = 400

export default createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, saved) {
    if (saved) return saved
    if (!to.hash) return { top: 0 }
    const delay = to.path === from.path ? 0 : PAGE_FADE_MS
    return new Promise((resolve) => {
      setTimeout(() => resolve({ el: to.hash, behavior: 'smooth' }), delay)
    })
  },
})
