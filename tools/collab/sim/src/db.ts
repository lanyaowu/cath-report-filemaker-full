// テスト用の in-memory DB（MongoDB の代わり。api.ts が使う操作だけ）
export const COLL = { patients: 'patients', reports: 'cath_reports', masters: 'masters', options: 'option_categories', optionHistory: 'option_category_history' } as const;
const store: Record<string, Map<string, any>> = {};
const tick = () => new Promise((r) => setImmediate(r));
const get = (n: string) => (store[n] ??= new Map());
function match(d: any, f: any): boolean {
  for (const [k, v] of Object.entries(f ?? {})) {
    if (k === '$or') { if (!(v as any[]).some((x) => match(d, x))) return false; continue; }
    if (k === '$and') { if (!(v as any[]).every((x) => match(d, x))) return false; continue; }
    const dv = k.split('.').reduce((o: any, p) => o?.[p], d);
    if (v && typeof v === 'object' && !Array.isArray(v)) {
      const o = v as any;
      if ('$ne' in o && dv === o.$ne) return false;
      if ('$exists' in o && (dv !== undefined) !== o.$exists) return false;
      if ('$in' in o && !o.$in.some((x: any) => (x === null ? dv == null : x === dv))) return false;
      continue;
    }
    if (dv !== v) return false;
  }
  return true;
}
const clone = (x: any) => JSON.parse(JSON.stringify(x));
export function coll(name: string): any {
  const m = get(name);
  return {
    async findOne(f: any) { await tick(); for (const d of m.values()) if (match(d, f)) return clone(d); return null; },
    async replaceOne(f: any, doc: any, o?: any) { await tick(); for (const [k, d] of m) if (match(d, f)) { m.set(k, { _id: k, ...clone(doc) }); return { matchedCount: 1 }; } if (o?.upsert) m.set(f._id, { _id: f._id, ...clone(doc) }); return { matchedCount: 0 }; },
    async updateOne(f: any, u: any) { await tick(); for (const [k, d] of m) if (match(d, f)) { m.set(k, { ...d, ...clone(u.$set) }); return { matchedCount: 1 }; } return { matchedCount: 0 }; },
    async insertOne(doc: any) { await tick();
      if (m.has(doc._id)) throw Object.assign(new Error('E11000 duplicate key _id'), { code: 11000 });
      if (name === 'patients' && doc.patientId && [...m.values()].some((d) => d.patientId === doc.patientId)) throw Object.assign(new Error('E11000 duplicate key patientId'), { code: 11000 });
      m.set(doc._id ?? String(m.size + 1), clone(doc)); return {}; },
    async deleteOne(f: any) { await tick(); for (const [k, d] of m) if (match(d, f)) { m.delete(k); return { deletedCount: 1 }; } return { deletedCount: 0 }; },
    async countDocuments(f: any) { await tick(); return [...m.values()].filter((d) => match(d, f)).length; },
    find(f: any) { const list = [...m.values()].filter((d) => match(d, f)).map(clone); const c = { sort: () => c, limit: () => c, toArray: async () => list }; return c; },
  };
}
export const toDoc = (o: any) => { const { id, ...rest } = o; delete rest._id; return { _id: id, ...rest }; };
export const fromDoc = (d: any) => { if (!d) return null; const { _id, ...rest } = d; return { id: String(_id), ...rest }; };
export async function seed() { return { patients: 0, reports: 0 }; }
export const __store = store;
