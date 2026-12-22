import { signal } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { Router } from '@angular/router';

import { card } from '../../../testing/fixtures';
import { render } from '../../../testing/render';
import { AlgoStore } from '../../core/algo.store';
import { AlgoCard } from '../../core/api.types';
import { AlgoIndex } from './algo-index';

describe('AlgoIndex', () => {
  const algos = signal<AlgoCard[]>([]);

  function show(wide: boolean | undefined) {
    Object.defineProperty(window, 'matchMedia', {
      value: wide === undefined ? undefined : () => ({ matches: wide }),
      configurable: true,
    });
    const r = render(AlgoIndex, {}, [{ provide: AlgoStore, useValue: { algos } }]);
    const navigate = vi.spyOn(TestBed.inject(Router), 'navigate').mockResolvedValue(true);
    return { ...r, navigate };
  }

  beforeEach(() => algos.set([]));

  it('opens the first algo on a wide screen once the list arrives', () => {
    const { f, navigate } = show(true);
    f.detectChanges();
    expect(navigate).not.toHaveBeenCalled();
    algos.set([card()]);
    f.detectChanges();
    expect(navigate).toHaveBeenCalledWith(['/algos', 'trend-rider'], { replaceUrl: true });
  });

  it('stays on the list on a phone, or without matchMedia', () => {
    for (const wide of [false, undefined]) {
      algos.set([card()]);
      const { f, navigate, el } = show(wide);
      f.detectChanges();
      expect(navigate).not.toHaveBeenCalled();
      expect(el.textContent).toContain('Pick an algo');
      TestBed.resetTestingModule();
    }
  });
});
