import { render, text } from '../../../testing/render';
import { C } from '../../core/contract';
import { Landing } from './landing';

describe('Landing', () => {
  it('explains the product with the shared numbers and links to sign-in', () => {
    const { el } = render(Landing);
    const t = text(el);
    expect(t).toContain(`Know by ${C.CHECK_END}`);
    expect(t).toContain(`${C.MIN_CREDIT_POINTS} points`);
    expect(t).toContain('never places an order');
    expect(el.querySelectorAll('.step').length).toBe(3);
    expect(el.querySelectorAll('.ico svg').length).toBe(3);
    expect(el.querySelector('a.btn.primary')!.getAttribute('href')).toBe('/signin');
  });
});
