import { useEffect, useState } from 'react'

import Button from './Button.jsx'

export default function CopyButton({ text, label = 'Salin', variant = 'secondary' }) {
  const [copied, setCopied] = useState(false)

  useEffect(() => {
    if (!copied) return undefined
    const timer = setTimeout(() => setCopied(false), 2000)
    return () => clearTimeout(timer)
  }, [copied])

  async function copy() {
    await navigator.clipboard.writeText(text)
    setCopied(true)
  }

  return (
    <Button variant={variant} onClick={copy}>
      {copied ? 'Tersalin' : label}
    </Button>
  )
}