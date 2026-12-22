import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { EnvironmentProviders, Provider, Type } from '@angular/core';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { providePrimeNG } from 'primeng/config';

/** Creates a component with HTTP testing, an empty router and PrimeNG, then sets its inputs. */
export function render<T>(
  type: Type<T>,
  inputs: Record<string, unknown> = {},
  providers: (Provider | EnvironmentProviders)[] = [],
): { f: ComponentFixture<T>; el: HTMLElement; c: T } {
  TestBed.resetTestingModule();
  TestBed.configureTestingModule({
    providers: [provideHttpClient(), provideHttpClientTesting(), provideRouter([]), providePrimeNG(), ...providers],
  });
  const f = TestBed.createComponent(type);
  for (const [k, v] of Object.entries(inputs)) {
    f.componentRef.setInput(k, v);
  }
  f.detectChanges();
  return { f, el: f.nativeElement as HTMLElement, c: f.componentInstance };
}

/** Visible text, with a space between elements and runs of white space collapsed. */
export function text(el: Node): string {
  const parts: string[] = [];
  const walk = el.ownerDocument!.createTreeWalker(el, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    parts.push(walk.currentNode.textContent ?? '');
  }
  return parts.join(' ').replace(/\s+/g, ' ').trim();
}
