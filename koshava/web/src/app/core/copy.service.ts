import { DOCUMENT } from '@angular/common';
import { Injectable, inject } from '@angular/core';

/** Copies text to the clipboard. Returns false when the browser refuses. */
@Injectable({ providedIn: 'root' })
export class CopyService {
  private readonly doc = inject(DOCUMENT);

  async copy(text: string): Promise<boolean> {
    try {
      await this.doc.defaultView!.navigator.clipboard.writeText(text);
      return true;
    } catch {
      return false;
    }
  }
}
