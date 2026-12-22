import { DOCUMENT } from '@angular/common';
import { Injectable, effect, inject, signal } from '@angular/core';

export const THEME_KEY = 'koshava.theme';
export const DARK_CLASS = 'dark';
const DARK_QUERY = '(prefers-color-scheme: dark)';

/** Light or dark. Remembers the choice in this browser when storage is available. */
@Injectable({ providedIn: 'root' })
export class ThemeService {
  private readonly doc = inject(DOCUMENT);
  readonly dark = signal(this.initial());

  constructor() {
    effect(() => {
      const dark = this.dark();
      this.doc.documentElement.classList.toggle(DARK_CLASS, dark);
      this.doc.documentElement.style.colorScheme = dark ? 'dark' : 'light';
    });
  }

  toggle(): void {
    this.dark.update((d) => !d);
    this.store(this.dark() ? 'dark' : 'light');
  }

  private initial(): boolean {
    const saved = this.read();
    if (saved === 'dark' || saved === 'light') {
      return saved === 'dark';
    }
    return this.doc.defaultView?.matchMedia?.(DARK_QUERY).matches ?? false;
  }

  private read(): string | null {
    try {
      return this.doc.defaultView?.localStorage.getItem(THEME_KEY) ?? null;
    } catch {
      return null;
    }
  }

  private store(value: string): void {
    try {
      this.doc.defaultView?.localStorage.setItem(THEME_KEY, value);
    } catch {
      // Private mode or blocked storage: the choice lasts until the page closes.
    }
  }
}
