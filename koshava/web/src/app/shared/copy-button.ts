import { ChangeDetectionStrategy, Component, inject, input, signal } from '@angular/core';

import { CopyService } from '../core/copy.service';

export const COPIED_MS = 1600;

/** A small button that copies a contract name, then says so. */
@Component({
  selector: 'k-copy',
  template: `
    <button type="button" class="copy" (click)="copy()" [attr.aria-label]="'Copy ' + text()">
      <span class="txt">{{ text() }}</span>
      <span class="state" aria-live="polite">{{ state() }}</span>
    </button>
  `,
  styles: `
    .copy {
      display: inline-flex; align-items: center; gap: 10px; min-height: 36px; max-width: 100%;
      padding: 6px 10px; border: 1px solid var(--k-line); border-radius: 8px;
      background: var(--k-panel); color: var(--k-ink); font: inherit; font-size: 13px; cursor: pointer;
    }
    .copy:hover { border-color: var(--k-selb); }
    .txt { font-variant-numeric: tabular-nums; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .state { color: var(--k-muted); font-size: 12px; white-space: nowrap; }
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class CopyButton {
  private readonly clip = inject(CopyService);
  readonly text = input.required<string>();
  protected readonly state = signal('Copy');

  async copy(): Promise<void> {
    const ok = await this.clip.copy(this.text());
    this.state.set(ok ? 'Copied' : 'Select and copy');
    setTimeout(() => this.state.set('Copy'), COPIED_MS);
  }
}
