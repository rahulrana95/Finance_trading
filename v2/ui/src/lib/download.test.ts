import { afterEach, describe, expect, it, vi } from 'vitest'
import { downloadText, fileName } from './download'

afterEach(() => vi.restoreAllMocks())

describe('download', () => {
  it('hands the browser a file and frees it after', () => {
    const create = vi.fn(() => 'blob:x')
    const revoke = vi.fn()
    Object.assign(URL, { createObjectURL: create, revokeObjectURL: revoke })
    const click = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => undefined)
    downloadText('a.csv', 'x,y')
    expect(create).toHaveBeenCalledOnce()
    expect(click).toHaveBeenCalledOnce()
    expect(revoke).toHaveBeenCalledWith('blob:x')
  })
  it('makes a safe file name', () => expect(fileName('^NSEI', '1d', 'my periods')).toBe('_NSEI-1d-my_periods.csv'))
})
