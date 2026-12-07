import { api } from './src/routes/api.ts';
import { auditLog } from './src/auth.ts';
import { __store } from './src/db.ts';
const U = {
  doc: { username: 'yamada', displayName: '山田 太郎', roles: ['doctor'] },
  sec: { username: 'suzuki', displayName: '鈴木 花子', roles: ['secretary'] },
  view: { username: 'view', displayName: '閲覧 一郎', roles: ['viewer'] },
  admin: { username: 'admin', displayName: '管理者', roles: ['admin'] },
  doc2: { username: 'sato', displayName: '佐藤 健一', roles: ['doctor'] },
};
const routes = (api as any).routes;
async function call(method: string, path: string, user: any, body?: any) {
  const parts = path.split('/').filter(Boolean);
  const r = routes.find((x: any) => { if (x.method !== method) return false; const ps = x.path.split('/').filter(Boolean); return ps.length === parts.length && ps.every((p: string, i: number) => p.startsWith(':') || p === parts[i]); });
  const params: any = {}; r.path.split('/').filter(Boolean).forEach((p: string, i: number) => { if (p.startsWith(':')) params[p.slice(1)] = decodeURIComponent(parts[i]); });
  const req: any = { method, params, body: body === undefined ? undefined : JSON.parse(JSON.stringify(body)), query: {}, user, ip: '127.0.0.1', get: () => '' };
  return await new Promise<any>((resolve) => {
    const res: any = { code: 200, status(c: number) { this.code = c; return this; }, json(b: any) { resolve({ status: this.code, body: b }); return this; }, end() { resolve({ status: this.code }); } };
    let i = 0; const next = (e?: any) => { if (e) return resolve({ status: 500, body: { error: String(e.message) } }); const h = r.hs[i++]; h(req, res, next); }; next();
  });
}
const show = (label: string, x: any) => console.log(`  ${label}: ${x.status}${x.body?.error ? ' ' + x.body.error : x.body?.version !== undefined ? ' version=' + x.body.version : ''}`);
const P = (o: any = {}) => ({ id: 'pt-1', patientId: '1001', name: '大動 脈男', allergy: { contrast: false }, ...o });
const R = (o: any = {}) => ({ id: 'rp-1', patientRef: 'pt-1', status: '入力中', verified: false, header: { studyDate: '2026-12-01', registrant: '' }, cathRecord: { memo: '' }, pci: { memo: '' }, history: [{ at: 't0', by: '', action: '新規作成' }], ...o });

async function main() {
  console.log('S0 初回作成（version なし → 0）');
  show('患者 PUT', await call('PUT', '/patients/pt-1', U.sec, P()));
  show('レポート PUT', await call('PUT', '/reports/rp-1', U.sec, R()));

  console.log('S1 同じレポートを 2 人が開き、別の項目を順に保存');
  const a = (await call('GET', '/reports/rp-1', U.sec)).body, b = (await call('GET', '/reports/rp-1', U.doc)).body;
  console.log('  A,B が読んだ version =', a.version, b.version);
  show('A(秘書) cathRecord を保存', await call('PUT', '/reports/rp-1', U.sec, { ...a, cathRecord: { memo: 'A の入力' } }));
  show('B(医師) pci を保存', await call('PUT', '/reports/rp-1', U.doc, { ...b, pci: { memo: 'B の入力' } }));
  console.log('S1b B が再読込して入れ直す');
  const b2 = (await call('GET', '/reports/rp-1', U.doc)).body;
  show('B 再保存', await call('PUT', '/reports/rp-1', U.doc, { ...b2, pci: { memo: 'B の入力' } }));
  const now = (await call('GET', '/reports/rp-1', U.doc)).body;
  console.log('  結果 cathRecord=', now.cathRecord.memo, ' pci=', now.pci.memo, ' history=', now.history.map((h: any) => `${h.action}/${h.by}`).join(', '));

  console.log('S2 同じ version で同時に保存（Promise.all）');
  const c = (await call('GET', '/reports/rp-1', U.sec)).body;
  const [x, y] = await Promise.all([call('PUT', '/reports/rp-1', U.sec, { ...c, cathRecord: { memo: 'X' } }), call('PUT', '/reports/rp-1', U.doc, { ...c, pci: { memo: 'Y' } })]);
  show('秘書', x); show('医師', y);

  console.log('S3 閲覧者・version なし');
  const d = (await call('GET', '/reports/rp-1', U.view)).body;
  show('閲覧者の保存', await call('PUT', '/reports/rp-1', U.view, { ...d, cathRecord: { memo: 'V' } }));
  show('閲覧者・古い version', await call('PUT', '/reports/rp-1', U.view, { ...d, version: 0 }));
  const { version: _v, ...nov } = d;
  show('version なしで保存', await call('PUT', '/reports/rp-1', U.sec, nov));

  console.log('S4 医師が確定、秘書は古い版のまま保存');
  const s = (await call('GET', '/reports/rp-1', U.sec)).body, dd = (await call('GET', '/reports/rp-1', U.doc)).body;
  show('医師 確定', await call('PUT', '/reports/rp-1', U.doc, { ...dd, status: '確定' }));
  show('秘書 保存（古い版）', await call('PUT', '/reports/rp-1', U.sec, { ...s, cathRecord: { memo: 'S' } }));
  const s2 = (await call('GET', '/reports/rp-1', U.sec)).body;
  show('秘書 再読込後に内容を変更', await call('PUT', '/reports/rp-1', U.sec, { ...s2, cathRecord: { memo: 'S2' } }));
  show('秘書 確定解除して変更', await call('PUT', '/reports/rp-1', U.sec, { ...s2, status: '入力中', cathRecord: { memo: 'S2' } }));
  show('秘書 登録者だけ変更', await call('PUT', '/reports/rp-1', U.sec, { ...s2, header: { ...s2.header, registrant: '鈴木 花子' } }));
  const s3 = (await call('GET', '/reports/rp-1', U.doc)).body;
  show('医師 照合', await call('PUT', '/reports/rp-1', U.doc, { ...s3, verified: true }));
  show('医師 確定中に削除', await call('DELETE', '/reports/rp-1', U.doc));
  const s4 = (await call('GET', '/reports/rp-1', U.doc)).body;
  show('医師 確定解除', await call('PUT', '/reports/rp-1', U.doc, { ...s4, status: '入力中' }));

  console.log('S5 削除と保存が重なる（医師が削除、秘書は開いたまま保存）');
  const e = (await call('GET', '/reports/rp-1', U.sec)).body;
  console.log('  秘書が開いた時の history =', e.history.length, '件, by=', e.history.map((h: any) => h.by).join('|'));
  show('医師 削除', await call('DELETE', '/reports/rp-1', U.doc));
  show('秘書 保存（照合済のレポート）', await call('PUT', '/reports/rp-1', U.sec, { ...e, cathRecord: { memo: '削除後の保存' } }));
  show('医師2 保存（同じ版を開いていた）', await call('PUT', '/reports/rp-1', U.doc2, { ...e, cathRecord: { memo: '削除後の保存' } }));
  const e2 = (await call('GET', '/reports/rp-1', U.sec)).body;
  console.log('  復活したレポート version=', e2?.version, ' history.by =', e2?.history.map((h: any) => h.by).join('|'));
  console.log('  監査ログ(末尾3)=', auditLog.slice(-3).map((l) => `${l.action}/${l.by}`).join(', '));

  console.log('S6 同じ患者の別レポート 2 件で、両方が患者を変更');
  await call('PUT', '/reports/rp-2', U.doc, R({ id: 'rp-2' }));
  const pa = (await call('GET', '/patients/pt-1', U.sec)).body, pb = (await call('GET', '/patients/pt-1', U.doc)).body;
  show('A 患者(アレルギー)', await call('PUT', '/patients/pt-1', U.sec, { ...pa, allergy: { contrast: true } }));
  show('B 患者(住所)', await call('PUT', '/patients/pt-1', U.doc, { ...pb, address: '東京' }));

  console.log('S7 患者は保存できてレポートが 409 → 同じ患者の版でもう一度保存（画面の再保存を再現）');
  const p7 = (await call('GET', '/patients/pt-1', U.sec)).body, r7 = (await call('GET', '/reports/rp-2', U.sec)).body;
  await call('PUT', '/reports/rp-2', U.doc, { ...r7, pci: { memo: '医師が先に保存' } });
  show('秘書 患者', await call('PUT', '/patients/pt-1', U.sec, { ...p7, phone: '03' }));
  show('秘書 レポート', await call('PUT', '/reports/rp-2', U.sec, { ...r7, cathRecord: { memo: '秘書' } }));
  show('秘書 再保存（患者）', await call('PUT', '/patients/pt-1', U.sec, { ...p7, phone: '03' }));

  console.log('S8 同じ患者IDの新規患者を 2 人が同時に登録');
  const [n1, n2] = await Promise.all([call('PUT', '/patients/pt-x', U.sec, P({ id: 'pt-x', patientId: '2002' })), call('PUT', '/patients/pt-y', U.doc, P({ id: 'pt-y', patientId: '2002' }))]);
  show('秘書', n1); show('医師', n2);
  show('順に登録した場合', await call('PUT', '/patients/pt-z', U.doc, P({ id: 'pt-z', patientId: '2002' })));

  console.log('S9 マスタ（医師・施設・デバイス）を 2 人の管理者が保存');
  show('管理者1', await call('PUT', '/masters', U.admin, { doctors: ['A'], hospitals: [], devices: [] }));
  show('管理者2', await call('PUT', '/masters', U.admin, { doctors: ['B'], hospitals: [], devices: [] }));
  console.log('  残った doctors =', JSON.stringify(__store.masters.get('default').doctors));

  console.log('S10 選択値マスタを 2 人の管理者が同じ版から保存');
  __store.option_categories = new Map([['APPROACH', { _id: 'APPROACH', name: 'アプローチ', screen: 'x', editable: true, version: 0, items: [{ code: 'R', label: '右橈骨', active: true, order: 1 }] }]]);
  const o = (await call('GET', '/options/APPROACH', U.admin)).body;
  const items1 = [...o.items, { code: 'L', label: '左橈骨', active: true, order: 2 }];
  const items2 = [...o.items, { code: 'F', label: '大腿', active: true, order: 2 }];
  show('管理者1', await call('PUT', '/options/APPROACH', U.admin, { ...o, items: items1 }));
  show('管理者2', await call('PUT', '/options/APPROACH', U.admin, { ...o, items: items2 }));
  show('秘書', await call('PUT', '/options/APPROACH', U.sec, { ...o, items: items2 }));
}
main();
