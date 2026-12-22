/** Hands the browser a text file to save. */
export function downloadText(name: string, text: string, type = 'text/csv'): void {
  const url = URL.createObjectURL(new Blob([text], { type }))
  const a = document.createElement('a')
  a.href = url
  a.download = name
  a.click()
  URL.revokeObjectURL(url)
}

export const fileName = (...parts: string[]): string => `${parts.join('-').replace(/[^A-Za-z0-9._-]+/g, '_')}.csv`
