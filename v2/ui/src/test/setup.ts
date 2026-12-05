import '@testing-library/jest-dom/vitest'
import { afterEach, vi } from 'vitest'
import { cleanup } from '@testing-library/react'
import { fake } from './fakeChart'

// jsdom has no PointerEvent; a MouseEvent carries the same clientX.
if (!('PointerEvent' in window)) Object.assign(window, { PointerEvent: MouseEvent })

vi.mock('klinecharts', async () => (await import('./fakeChart')).fakeKlinecharts)

afterEach(() => {
  cleanup()
  sessionStorage.clear()
  fake.reset()
})
