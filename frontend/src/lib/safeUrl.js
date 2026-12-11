// Links from the API are rendered as clickable hrefs. Vue does not block
// `javascript:` or `data:` URLs, so only plain https:// links are allowed
// through — anything else renders no link at all (defence in depth: the
// backend also rejects non-https URLs when content is written).
export function safeUrl(url) {
  return typeof url === 'string' && /^https:\/\/[^\s]+$/i.test(url) ? url : null
}
