import { TestBed } from '@angular/core/testing';

import { CopyService } from './copy.service';

describe('CopyService', () => {
  afterEach(() => vi.restoreAllMocks());

  it('copies and reports success', async () => {
    const writeText = vi.fn().mockResolvedValue(undefined);
    Object.defineProperty(navigator, 'clipboard', { value: { writeText }, configurable: true });
    expect(await TestBed.inject(CopyService).copy('NIFTY')).toBe(true);
    expect(writeText).toHaveBeenCalledWith('NIFTY');
  });

  it('reports failure when the browser refuses', async () => {
    Object.defineProperty(navigator, 'clipboard', {
      value: { writeText: vi.fn().mockRejectedValue(new Error('denied')) },
      configurable: true,
    });
    expect(await TestBed.inject(CopyService).copy('NIFTY')).toBe(false);
  });
});
