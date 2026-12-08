<script setup>
import HeroSection from '../components/chapters/HeroSection.vue'
import StoryChapter from '../components/chapters/StoryChapter.vue'
import InventionsChapter from '../components/chapters/InventionsChapter.vue'
import HonoursChapter from '../components/chapters/HonoursChapter.vue'
import CredentialsChapter from '../components/chapters/CredentialsChapter.vue'
import ContactChapter from '../components/chapters/ContactChapter.vue'
</script>

<template>
  <div>
    <!-- the library hero opens onto five chapters in layered night tones -->
    <HeroSection />
    <StoryChapter />
    <InventionsChapter />
    <HonoursChapter />
    <CredentialsChapter />
    <ContactChapter />
  </div>
</template>
