import {
  ChangeDetectionStrategy,
  Component,
  ElementRef,
  OnInit,
  inject,
  signal,
  viewChild,
} from '@angular/core';
import { Router, RouterLink } from '@angular/router';
import { firstValueFrom } from 'rxjs';

import { ApiService } from '../../core/api.service';
import { HOME_PATH } from '../../core/auth.guard';
import { AuthService } from '../../core/auth.service';
import { C } from '../../core/contract';
import { GoogleIdentityService } from '../../core/google-identity.service';
import { ThemeService } from '../../core/theme.service';
import { Logo } from '../../shared/logo';
import { RisingChart } from '../../shared/rising-chart';

export const NOT_SET_UP = 'Sign-in is not set up on this server yet.';
export const GOOGLE_DOWN = 'Google sign-in could not load. Check your connection, then reload.';

@Component({
  selector: 'k-signin',
  imports: [RouterLink, Logo, RisingChart],
  templateUrl: './signin.html',
  styleUrl: './signin.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class SignIn implements OnInit {
  private readonly api = inject(ApiService);
  private readonly auth = inject(AuthService);
  private readonly google = inject(GoogleIdentityService);
  private readonly theme = inject(ThemeService);
  private readonly router = inject(Router);

  protected readonly C = C;
  protected readonly slot = viewChild.required<ElementRef<HTMLElement>>('slot');
  protected readonly error = signal<string | null>(null);
  protected readonly busy = signal(false);
  protected readonly ready = signal(false);

  /** The set-up started on init; tests wait on it. */
  started: Promise<void> = Promise.resolve();

  ngOnInit(): void {
    this.started = this.setUp();
  }

  async setUp(): Promise<void> {
    try {
      const { googleClientId } = await firstValueFrom(this.api.config());
      if (!googleClientId) {
        this.error.set(NOT_SET_UP);
        return;
      }
      await this.google.renderButton(
        this.slot().nativeElement,
        googleClientId,
        (credential) => void this.finish(credential),
        this.theme.dark(),
      );
      this.ready.set(true);
    } catch {
      this.error.set(GOOGLE_DOWN);
    }
  }

  async finish(credential: string): Promise<void> {
    this.busy.set(true);
    this.error.set(null);
    const problem = await this.auth.signIn(credential);
    this.busy.set(false);
    if (problem) {
      this.error.set(problem);
    } else {
      await this.router.navigateByUrl(HOME_PATH);
    }
  }
}
