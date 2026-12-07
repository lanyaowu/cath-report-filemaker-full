import http from 'node:http';
import { readFileSync } from 'node:fs';
import { api } from './src/routes/api.ts';
import { __store } from './src/db.ts';
import { auditLog } from './src/auth.ts';
const S = '/mnt/user-data/uploads/cathreport/sample-data/';
const load = (f: string) => JSON.parse(readFileSync(S + f, 'utf-8'));
__store.patients = new Map(load('patients.json').map((p: any) => { const { id, ...r } = p; return [id, { _id: id, ...r }]; }));
__store.cath_reports = new Map(load('reports.json').map((p: any) => { const { id, ...r } = p; return [id, { _id: id, ...r }]; }));
__store.masters = new Map([['default', { _id: 'default', ...load('masters.json') }]]);
__store.option_categories = new Map(load('option-masters.json').map((d: any) => [d.code, { _id: d.code, name: d.name, screen: d.screen, editable: d.editable, items: d.items, version: 0 }]));
const USERS: Record<string, any> = {
  yamada: { username: 'yamada', displayName: '山田 太郎', roles: ['doctor'] },
  suzuki: { username: 'suzuki', displayName: '鈴木 花子', roles: ['secretary'] },
  view: { username: 'view', displayName: '閲覧 一郎', roles: ['viewer'] },
  admin: { username: 'admin', displayName: '管理者', roles: ['admin'] },
};
const html = readFileSync('/mnt/user-data/uploads/cathreport/demo/cath-report-demo.html');
const routes = (api as any).routes;
http.createServer((req, res) => {
  const url = new URL(req.url!, 'http://x');
  if (!url.pathname.startsWith('/api')) { res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }); return res.end(html); }
  let raw = ''; req.on('data', (c) => (raw += c)); req.on('end', () => {
    const path = url.pathname.slice(4); const method = req.method!;
    const send = (code: number, b?: any) => { res.writeHead(code, { 'content-type': 'application/json' }); res.end(b === undefined ? '' : JSON.stringify(b)); };
    const body = raw ? JSON.parse(raw) : undefined;
    if (path === '/auth/login') { const u = USERS[body.username]; return u ? send(200, { token: u.username, expiresAt: null, user: u }) : send(401, { error: 'ユーザー名またはパスワードが違います' }); }
    const tok = (req.headers.authorization ?? '').replace('Bearer ', ''); const user = USERS[tok];
    if (!user && path !== '/health') return send(401, { error: 'ログインが必要です' });
    if (path === '/auth/me') return send(200, user);
    if (path === '/auth/logout') return send(204);
    const parts = path.split('/').filter(Boolean);
    const r = routes.find((x: any) => { if (x.method !== method) return false; const ps = x.path.split('/').filter(Boolean); return ps.length === parts.length && ps.every((p: string, i: number) => p.startsWith(':') || p === parts[i]); });
    if (!r) return send(404, { error: 'not found' });
    const params: any = {}; r.path.split('/').filter(Boolean).forEach((p: string, i: number) => { if (p.startsWith(':')) params[p.slice(1)] = decodeURIComponent(parts[i]); });
    const q: any = Object.fromEntries(url.searchParams);
    const rq: any = { method, params, body, query: q, user, ip: '127.0.0.1', get: () => '' };
    const rs: any = { code: 200, status(c: number) { this.code = c; return this; }, json(b: any) { send(this.code, b); console.log(`${method} ${path} ${user?.username} -> ${this.code} ${b?.error ?? (b?.version !== undefined ? 'v' + b.version : '')}`); return this; }, end() { send(this.code); console.log(`${method} ${path} -> ${this.code}`); } };
    let i = 0; const next = (e?: any) => { if (e) return rs.status(500).json({ error: 'サーバーでエラーが発生しました' }); r.hs[i++](rq, rs, next); }; next();
  });
}).listen(8080, () => console.log('listening 8080'));
