import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';

import { Action } from '../core/contract';

export const ACTION_LABEL: Record<Action, string> = {
  [Action.ENTER]: 'Enter',
  [Action.NO_ENTRY]: 'No entry',
  [Action.ERROR]: 'No answer',
};

/** Today's answer as a small label: ENTER is solid ink, NO ENTRY is quiet, ERROR is outlined. */
@Component({
  selector: 'k-action-chip',
  template: `<span class="chip" [class.enter]="enter()" [class.error]="error()">{{ label() }}</span>`,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class ActionChip {
  readonly action = input.required<Action>();
  protected readonly label = computed(() => ACTION_LABEL[this.action()]);
  protected readonly enter = computed(() => this.action() === Action.ENTER);
  protected readonly error = computed(() => this.action() === Action.ERROR);
}
