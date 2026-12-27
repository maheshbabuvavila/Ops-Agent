import { Component, inject, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';

const API = 'http://127.0.0.1:8000';

@Component({ selector: 'app-root', templateUrl: './app.html', styleUrl: './app.css' })
export class App {
  private http = inject(HttpClient);
  servers = signal<any[]>([]);
  actions = signal<any[]>([]);
  message = signal('');

  constructor() { this.load(); }

  load() {
    this.http.get<any[]>(`${API}/servers`).subscribe(data => this.servers.set(data));
    this.http.get<any[]>(`${API}/actions`).subscribe(data => this.actions.set(data));
  }

  ask(description: string) {
    this.send('/agent/suggest', { description });
  }

  decide(id: number, decision: string) {
    this.send(`/actions/${id}/${decision}`, {});
  }

  private send(path: string, body: object) {
    this.message.set('Working...');
    this.http.post(API + path, body).subscribe({
      next: () => { this.message.set(''); this.load(); },
      error: () => this.message.set('Request failed. Check the API terminal.'),
    });
  }
}