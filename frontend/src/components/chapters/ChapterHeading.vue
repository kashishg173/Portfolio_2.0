<script setup>
defineProps({
  numeral: { type: String, required: true },
  label: { type: String, required: true },
  title: { type: String, required: true },
  lede: { type: String, default: '' },
})
</script>

<template>
  <header class="max-w-4xl">
    <p class="eyebrow"><span aria-hidden="true">&#10022;</span> Chapter {{ numeral }} · {{ label }}</p>
    <h2 class="heading-2 mt-4">{{ title }}</h2>
    <p v-if="lede" class="mt-5 text-[clamp(1.125rem,1rem+0.3vw,1.375rem)] text-fg-muted">{{ lede }}</p>
  </header>
</template>
