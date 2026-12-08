export function formatDate(value) {
  if (!value) return '—'
  // The API returns naive UTC timestamps; treat them as UTC.
  const iso = /[zZ]|[+-]\d{2}:?\d{2}$/.test(value) ? value : `${value}Z`
  const date = new Date(iso)
  if (Number.isNaN(date.getTime())) return '—'
  return date.toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })
}

// "setup, Onboarding ,setup" -> ["setup", "Onboarding"] (the backend normalizes case).
export function parseTags(text) {
  const seen = new Set()
  const tags = []
  for (const part of text.split(',')) {
    const tag = part.trim()
    const key = tag.toLowerCase()
    if (tag && !seen.has(key)) {
      seen.add(key)
      tags.push(tag)
    }
  }
  return tags
}

export function formatScore(score) {
  return `${Math.round(score * 100)}% match`
}

// Article previews are cut from raw markdown; show them as plain text.
export function stripMarkdown(text) {
  return text
    .replace(/^#{1,6}\s+/gm, '')
    .replace(/^[-*]\s+/gm, '')
    .replace(/(\*\*|`)/g, '')
    .replace(/\s*\n+\s*/g, ' ')
    .trim()
}
