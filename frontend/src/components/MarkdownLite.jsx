// Minimal, safe renderer for the "plain text / simple markdown" article
// content (rich-text editing is out of scope). It builds React elements, never
// raw HTML, so article content cannot inject markup or scripts.
import { Fragment } from 'react'

function renderInline(text) {
  const parts = text.split(/(`[^`]+`|\*\*[^*]+\*\*)/g)
  return parts.map((part, index) => {
    if (part.startsWith('`') && part.endsWith('`') && part.length > 2) {
      return <code key={index}>{part.slice(1, -1)}</code>
    }
    if (part.startsWith('**') && part.endsWith('**') && part.length > 4) {
      return <strong key={index}>{part.slice(2, -2)}</strong>
    }
    return <Fragment key={index}>{part}</Fragment>
  })
}

export default function MarkdownLite({ text }) {
  const blocks = text.replace(/\r\n/g, '\n').split(/\n{2,}/)

  return (
    <div className="prose">
      {blocks.map((block, index) => {
        const trimmed = block.trim()
        if (!trimmed) return null

        const heading = trimmed.match(/^(#{1,4})\s+(.*)$/s)
        if (heading) {
          // Article page already has an <h1>, so content headings start at h2.
          const level = Math.min(heading[1].length + 1, 5)
          const Tag = `h${level}`
          return <Tag key={index}>{renderInline(heading[2])}</Tag>
        }

        const lines = trimmed.split('\n')
        if (lines.every((line) => /^[-*]\s+/.test(line))) {
          return (
            <ul key={index}>
              {lines.map((line, i) => (
                <li key={i}>{renderInline(line.replace(/^[-*]\s+/, ''))}</li>
              ))}
            </ul>
          )
        }
        if (lines.every((line) => /^\d+\.\s+/.test(line))) {
          return (
            <ol key={index}>
              {lines.map((line, i) => (
                <li key={i}>{renderInline(line.replace(/^\d+\.\s+/, ''))}</li>
              ))}
            </ol>
          )
        }

        return <p key={index}>{renderInline(trimmed)}</p>
      })}
    </div>
  )
}
