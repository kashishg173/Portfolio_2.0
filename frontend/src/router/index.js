import { createRouter, createWebHistory } from 'vue-router'

const routes = [
    { path: '/', name: 'home', component: () => import('../views/view.vue') },
  // { path: '/', name: 'home', component: () => import('../views/HomeView.vue') },
  // { path: '/about', name: 'about', component: () => import('../views/AboutView.vue') },
  // { path: '/projects', name: 'projects', component: () => import('../views/ProjectsView.vue') },
  // { path: '/ai-lab', name: 'ai-lab', component: () => import('../views/AiLabView.vue') },
  // { path: '/contact', name: 'contact', component: () => import('../views/ContactView.vue') },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
