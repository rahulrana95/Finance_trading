import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { list } from '../../testing/fixtures';
import { AlgoStore, LOAD_ERROR, REFRESH_MS } from './algo.store';

describe('AlgoStore', () => {
  let store: AlgoStore;
  let http: HttpTestingController;

  beforeEach(() => {
    vi.useFakeTimers();
    TestBed.configureTestingModule({ providers: [provideHttpClient(), provideHttpClientTesting()] });
    store = TestBed.inject(AlgoStore);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    store.stop();
    vi.useRealTimers();
  });

  it('starts empty', () => {
    expect(store.algos()).toEqual([]);
    expect(store.market()).toBeNull();
    expect(store.byId('trend-rider')).toBeUndefined();
  });

  it('loads, refreshes on a timer, and starts only once', () => {
    store.start();
    store.start();
    expect(store.loading()).toBe(true);
    http.expectOne('/api/algos').flush(list());
    expect(store.loading()).toBe(false);
    expect(store.algos().length).toBe(2);
    expect(store.market()).toBe('open');
    expect(store.byId('swing-pilot')?.name).toBe('Swing Pilot');

    vi.advanceTimersByTime(REFRESH_MS);
    http.expectOne('/api/algos').flush(list({ algos: [] }));
    expect(store.algos()).toEqual([]);

    store.stop();
    vi.advanceTimersByTime(REFRESH_MS);
    http.expectNone('/api/algos');
  });

  it('keeps the last answer when a refresh fails, then clears the error on success', () => {
    store.load();
    http.expectOne('/api/algos').flush(list());
    store.load();
    http.expectOne('/api/algos').flush({}, { status: 500, statusText: 'x' });
    expect(store.error()).toBe(LOAD_ERROR);
    expect(store.algos().length).toBe(2);
    expect(store.loading()).toBe(false);
    store.load();
    http.expectOne('/api/algos').flush(list());
    expect(store.error()).toBeNull();
  });
});
