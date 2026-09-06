<script setup>
import HelloWorld from './components/HelloWorld.vue'
</script>

<template>
  <div class="min-h-screen flex flex-col">
    <nav class="p-4 border-b flex gap-4">
      <router-link to="/">Home</router-link>
      <router-link to="/about">About</router-link>
      <router-link to="/projects">Projects</router-link>
      <router-link to="/ai-lab">AI Lab</router-link>
      <router-link to="/contact">Contact</router-link>
    </nav>
    <main class="flex-1">
      <router-view />
    </main>
  </div>
</template>
