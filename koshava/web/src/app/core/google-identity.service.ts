import { DOCUMENT } from '@angular/common';
import { Injectable, inject } from '@angular/core';

export const GSI_SRC = 'https://accounts.google.com/gsi/client';

export interface GoogleCredential {
  credential: string;
}

export interface GoogleId {
  initialize(config: {
    client_id: string;
    callback: (response: GoogleCredential) => void;
    ux_mode: 'popup';
    auto_select: boolean;
    itp_support: boolean;
  }): void;
  renderButton(parent: HTMLElement, options: Record<string, string | number>): void;
}

type GoogleWindow = Window & { google?: { accounts?: { id?: GoogleId } } };

/** Loads Google Identity Services once and draws its sign-in button. */
@Injectable({ providedIn: 'root' })
export class GoogleIdentityService {
  private readonly doc = inject(DOCUMENT);
  private loading?: Promise<GoogleId>;

  private current(): GoogleId | undefined {
    return (this.doc.defaultView as GoogleWindow | null)?.google?.accounts?.id;
  }

  load(): Promise<GoogleId> {
    const ready = this.current();
    if (ready) {
      return Promise.resolve(ready);
    }
    this.loading ??= new Promise<GoogleId>((resolve, reject) => {
      const script = this.doc.createElement('script');
      script.src = GSI_SRC;
      script.async = true;
      script.onload = () => {
        const id = this.current();
        if (id) {
          resolve(id);
        } else {
          reject(new Error('Google sign-in did not load'));
        }
      };
      script.onerror = () => {
        this.loading = undefined;
        reject(new Error('Google sign-in could not be reached'));
      };
      this.doc.head.appendChild(script);
    });
    return this.loading;
  }

  async renderButton(
    parent: HTMLElement,
    clientId: string,
    onCredential: (credential: string) => void,
    dark: boolean,
  ): Promise<void> {
    const id = await this.load();
    id.initialize({
      client_id: clientId,
      callback: (r) => onCredential(r.credential),
      ux_mode: 'popup',
      auto_select: false,
      itp_support: true,
    });
    id.renderButton(parent, {
      type: 'standard',
      theme: dark ? 'filled_black' : 'outline',
      size: 'large',
      shape: 'rectangular',
      text: 'continue_with',
      logo_alignment: 'left',
      width: Math.min(parent.clientWidth || 380, 400),
    });
  }
}
