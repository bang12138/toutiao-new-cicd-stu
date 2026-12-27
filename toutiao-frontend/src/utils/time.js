export function formatRelativeTime(value) {
  if (!value) return ''
  const normalized = typeof value === 'string' ? value.replace(' ', 'T') : value
  const date = new Date(normalized)
  if (Number.isNaN(date.getTime())) return String(value)

  const diff = Date.now() - date.getTime()
  const minute = 60 * 1000
  const hour = 60 * minute
  const day = 24 * hour

  if (diff >= 0 && diff < minute) return '刚刚'
  if (diff >= 0 && diff < hour) return `${Math.floor(diff / minute)} 分钟前`
  if (diff >= 0 && diff < day) return `${Math.floor(diff / hour)} 小时前`
  if (diff >= 0 && diff < 7 * day) return `${Math.floor(diff / day)} 天前`

  const now = new Date()
  const monthDay = `${date.getMonth() + 1}月${date.getDate()}日`
  return date.getFullYear() === now.getFullYear()
    ? monthDay
    : `${date.getFullYear()}年${monthDay}`
}

export function formatCount(value) {
  const n = Number(value) || 0
  if (n >= 10000) {
    return `${(n / 10000).toFixed(n >= 100000 ? 0 : 1)}万`
  }
  return String(n)
}
