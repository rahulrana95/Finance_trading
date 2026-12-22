import { DOCUMENT } from '@angular/common';
import { TestBed } from '@angular/core/testing';

import { DARK_CLASS, THEME_KEY, ThemeService } from './theme.service';

describe('ThemeService', () => {
  const root = () => TestBed.inject(DOCUMENT).documentElement;

  function make(prefersDark = false): ThemeService {
    Object.defineProperty(window, 'matchMedia', {
      value: () => ({ matches: prefersDark }),
      configurable: true,
    });
    TestBed.configureTestingModule({});
    const svc = TestBed.inject(ThemeService);
    TestBed.tick();
    return svc;
  }

  beforeEach(() => localStorage.clear());
  afterEach(() => {
    vi.restoreAllMocks();
    root().classList.remove(DARK_CLASS);
  });

  it('follows the system setting when nothing is saved', () => {
    expect(make(true).dark()).toBe(true);
    expect(root().classList.contains(DARK_CLASS)).toBe(true);
    expect(root().style.colorScheme).toBe('dark');
  });

  it('uses the saved choice over the system', () => {
    localStorage.setItem(THEME_KEY, 'light');
    expect(make(true).dark()).toBe(false);
  });

  it('ignores junk in storage', () => {
    localStorage.setItem(THEME_KEY, 'purple');
    expect(make(false).dark()).toBe(false);
  });

  it('toggles and remembers', () => {
    const svc = make(false);
    svc.toggle();
    TestBed.tick();
    expect(svc.dark()).toBe(true);
    expect(localStorage.getItem(THEME_KEY)).toBe('dark');
    expect(root().classList.contains(DARK_CLASS)).toBe(true);
    svc.toggle();
    TestBed.tick();
    expect(localStorage.getItem(THEME_KEY)).toBe('light');
    expect(root().style.colorScheme).toBe('light');
  });

  it('still works when storage is blocked', () => {
    vi.spyOn(Storage.prototype, 'getItem').mockImplementation(() => {
      throw new Error('blocked');
    });
    vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => {
      throw new Error('blocked');
    });
    const svc = make(false);
    expect(svc.dark()).toBe(false);
    expect(() => svc.toggle()).not.toThrow();
    expect(svc.dark()).toBe(true);
  });

  it('copes with a browser without matchMedia', () => {
    Object.defineProperty(window, 'matchMedia', { value: undefined, configurable: true });
    TestBed.configureTestingModule({});
    expect(TestBed.inject(ThemeService).dark()).toBe(false);
  });
});
