import { httpResource } from '@angular/common/http';
import { ChangeDetectionStrategy, Component, computed, inject, input, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { Skeleton } from 'primeng/skeleton';
import { Tab, TabList, TabPanel, TabPanels, Tabs } from 'primeng/tabs';

import { AlgoStore } from '../../core/algo.store';
import { API } from '../../core/api.service';
import { AlgoDetail, Results } from '../../core/api.types';
import { AlgoKind, C } from '../../core/contract';
import { EntryTicket } from './entry-ticket';
import { STAGE_LABEL, alerts, isStockResults } from './insights';
import { OverviewTab } from './overview-tab';
import { StockCard } from './stock-card';
import { StockTradesTab } from './stock-trades-tab';
import { TodayCard } from './today-card';
import { TradesTab } from './trades-tab';

export const TABS = { OVERVIEW: 'overview', TRADES: 'trades', ALERTS: 'alerts', RULES: 'rules' } as const;
export const NOT_FOUND = 404;

@Component({
  selector: 'k-algo-detail',
  imports: [RouterLink, Skeleton, Tabs, TabList, Tab, TabPanels, TabPanel, TodayCard, StockCard, OverviewTab, TradesTab, StockTradesTab, EntryTicket],
  templateUrl: './algo-detail.html',
  styleUrl: './algo-detail.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class AlgoDetailPage {
  private readonly store = inject(AlgoStore);
  /** Bound from the route (:id). */
  readonly id = input.required<string>();

  protected readonly TABS = TABS;
  protected readonly C = C;
  protected readonly STOCKS = AlgoKind.STOCKS;
  protected readonly tab = signal<string>(TABS.OVERVIEW);
  protected readonly ticketOpen = signal(false);

  protected readonly detail = httpResource<AlgoDetail>(() => `${API}/algos/${encodeURIComponent(this.id())}`);

  protected readonly algo = computed(() => (this.detail.hasValue() ? this.detail.value() : undefined));
  /** The list refreshes every few minutes, so its answer is the freshest one. */
  protected readonly fresher = computed(() => this.store.byId(this.id())?.today);
  protected readonly alerts = computed(() => {
    const d = this.fresher() ?? this.algo()?.today;
    const kind = this.algo()?.kind;
    return d ? alerts(d, this.store.market(), kind) : [];
  });
  protected readonly notFound = computed(() => {
    const e = this.detail.error() as { status?: number } | undefined;
    return e?.status === NOT_FOUND;
  });
  /** Backtest trades split by kind, so each table gets the shape it reads. */
  protected readonly stockResults = (a: AlgoDetail) => (isStockResults(a.results) ? a.results : null);
  /** Only asked after stockResults() said no, so what is left is an options backtest. */
  protected readonly optionResults = (a: AlgoDetail) => a.results as Results | null;
  protected readonly stage = computed(() => {
    const a = this.algo();
    return a ? STAGE_LABEL[a.stage] : '';
  });

  setTab(value: string | number | undefined): void {
    this.tab.set(String(value ?? TABS.OVERVIEW));
  }

  retry(): void {
    this.detail.reload();
  }
}
