<script setup>
import library from '../assets/library.webp'
</script>

<template>
  <!-- The dim, blurred night library — shared by the entrance and the hero,
       so entering the site never changes the room. Graded toward the
       blue-black palette so the candlelight reads gold, not red. -->
  <div class="backdrop" aria-hidden="true">
    <div class="backdrop__img" :style="{ backgroundImage: `url(${library})` }"></div>
    <div class="backdrop__grade"></div>
    <div class="backdrop__vignette"></div>
  </div>
</template>

<style scoped>
.backdrop,
.backdrop > div {
  position: absolute;
  inset: 0;
}

.backdrop {
  overflow: hidden;
  background: #101820;
}

.backdrop__img {
  inset: -2%;
  background-size: cover;
  background-position: center 40%;
  filter: blur(3px) brightness(0.82) saturate(0.75);
}

/* pull the warm photo toward the night palette */
.backdrop__grade {
  background: #101820;
  opacity: 0.28;
  mix-blend-mode: multiply;
}

.backdrop__vignette {
  background: radial-gradient(ellipse 85% 80% at 55% 45%, transparent 40%, rgb(10 15 21 / 0.75) 100%);
}
</style>
