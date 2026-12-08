// Cloudflare Turnstile: an invisible "are you human?" check. Real visitors
// almost never see anything; scripts can't get a valid token, and the
// backend rejects chat requests without one — so bots can't spend the
// Gemini budget. Each token is single-use, so we fetch a fresh one in the
// background after every question.

// Dev falls back to Cloudflare's official always-pass test key.
const SITE_KEY =
  import.meta.env.VITE_TURNSTILE_SITE_KEY || (import.meta.env.DEV ? '1x00000000000000000000AA' : '')

let scriptPromise

function loadScript() {
  scriptPromise ??= new Promise((resolve, reject) => {
    const script = document.createElement('script')
    script.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit'
    script.async = true
    script.onload = () => resolve(window.turnstile)
    script.onerror = () => {
      scriptPromise = undefined
      reject(new Error('turnstile-load-failed'))
    }
    document.head.appendChild(script)
  })
  return scriptPromise
}

export function createTurnstile(container) {
  if (!SITE_KEY) return { getToken: async () => null, destroy() {} }

  let widgetId = null
  let token = null
  let waiters = []

  const ready = loadScript().then((turnstile) => {
    widgetId = turnstile.render(container, {
      sitekey: SITE_KEY,
      appearance: 'interaction-only', // only shows if Cloudflare needs a click
      callback: (t) => {
        token = t
        waiters.splice(0).forEach((w) => w.resolve(t))
      },
      'expired-callback': () => (token = null),
      'error-callback': () => {
        token = null
        waiters.splice(0).forEach((w) => w.reject(new Error('turnstile-error')))
      },
    })
  })

  async function getToken() {
    await ready
    const t =
      token ??
      (await new Promise((resolve, reject) => {
        waiters.push({ resolve, reject })
        setTimeout(() => reject(new Error('turnstile-timeout')), 20000)
      }))
    token = null
    window.turnstile.reset(widgetId) // start fetching the next token now
    return t
  }

  function destroy() {
    if (widgetId !== null) window.turnstile?.remove(widgetId)
  }

  return { getToken, destroy }
}
