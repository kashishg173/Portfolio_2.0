<script setup>
// A natural ivory feather, drawn procedurally: a curved shaft with fine
// barbs, a few splits in the vane, and downy barbs near the base.
// Seeded, so it renders identically every time.
const uid = `feather-${Math.random().toString(36).slice(2, 8)}`

let seed = 7
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647)
const H = 300
const shaft = (t) => ({ x: 50 + 9 * Math.sin(t * 2.2) * (1 - t), y: H - t * H * 0.96 })
const splits = [0.42, 0.63, 0.78]

const barbs = []
for (const side of [-1, 1]) {
  for (let i = 0; i < 90; i++) {
    const t = 0.06 + (i / 90) * 0.92
    const p = shaft(t)
    const downy = t < 0.24
    let w = 44 * Math.pow(Math.sin(Math.PI * Math.min(1, (t - 0.03) / 0.98)), 0.75) * (side < 0 ? 1.08 : 0.9)
    if (downy) w *= 0.8 + rnd() * 0.5
    const nearSplit = splits.some((g) => Math.abs(t - g) < 0.012)
    const deg = (side < 0 ? 180 : 0) + side * (-30 - t * 22 + (nearSplit ? -12 : 0) + (rnd() - 0.5) * 4)
    const a = (deg * Math.PI) / 180
    const ex = p.x + Math.cos(a) * w
    const ey = p.y - Math.abs(Math.sin(a)) * w
    const cx = p.x + Math.cos(a) * w * 0.55 + side * 2
    const cy = p.y - Math.abs(Math.sin(a)) * w * 0.35
    barbs.push({
      d: `M${p.x.toFixed(1)} ${p.y.toFixed(1)} Q${cx.toFixed(1)} ${cy.toFixed(1)} ${ex.toFixed(1)} ${ey.toFixed(1)}`,
      width: downy ? 1.1 : 0.95,
      opacity: (downy ? 0.35 + rnd() * 0.25 : 0.7 + rnd() * 0.3).toFixed(2),
    })
  }
}

let shaftPath = ''
for (let t = 0; t <= 1.001; t += 0.05) {
  const p = shaft(t)
  shaftPath += `${t ? ' L' : 'M'}${p.x.toFixed(1)} ${p.y.toFixed(1)}`
}
</script>

<template>
  <svg viewBox="0 -10 100 320" aria-hidden="true">
    <defs>
      <linearGradient :id="uid" x1="0" y1="1" x2="0" y2="0">
        <stop offset="0" stop-color="#cdbfa6" />
        <stop offset=".5" stop-color="#efe7d6" />
        <stop offset="1" stop-color="#d9ccb4" />
      </linearGradient>
    </defs>
    <path
      v-for="(b, i) in barbs"
      :key="i"
      :d="b.d"
      :stroke="`url(#${uid})`"
      :stroke-width="b.width"
      :stroke-opacity="b.opacity"
      fill="none"
      stroke-linecap="round"
    />
    <path :d="shaftPath" stroke="#e8dcc4" stroke-width="1.6" fill="none" stroke-linecap="round" />
  </svg>
</template>
