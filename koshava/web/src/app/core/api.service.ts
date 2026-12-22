import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { AlgoDetail, AlgoList, AppConfig, Me } from './api.types';

export const API = '/api';

/** Every call the app makes to its own server. */
@Injectable({ providedIn: 'root' })
export class ApiService {
  private readonly http = inject(HttpClient);

  config(): Observable<AppConfig> {
    return this.http.get<AppConfig>(`${API}/config`);
  }

  me(): Observable<Me> {
    return this.http.get<Me>(`${API}/me`);
  }

  signIn(credential: string): Observable<Me> {
    return this.http.post<Me>(`${API}/auth/google`, { credential });
  }

  signOut(): Observable<void> {
    return this.http.post<void>(`${API}/auth/logout`, null);
  }

  algos(): Observable<AlgoList> {
    return this.http.get<AlgoList>(`${API}/algos`);
  }

  algo(id: string): Observable<AlgoDetail> {
    return this.http.get<AlgoDetail>(`${API}/algos/${encodeURIComponent(id)}`);
  }
}
