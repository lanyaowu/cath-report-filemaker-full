/**
 * 同時編集の保存（マージ）：変わった項目だけを、最新の文書に重ねる。
 *  - 画面は「開いた時の値（before）→ 自分の値（after）」の一覧（FieldChange）を送る。
 *  - サーバーは最新の文書で、その項目がまだ before のまま（または既に after）なら after を入れる。
 *  - 他の利用者が同じ項目を別の値に変えていたら「衝突」。resolve で自分（mine）・相手（theirs）を選べる。
 * 同じ処理を backend-node/src/merge.ts にも持つ（サーバーで使う。こちらは Local Storage 版と画面の取り込みで使う）。内容をそろえること。
 */

export interface FieldChange { path: string; before: unknown; after: unknown }
export interface Conflict { path: string; base: unknown; mine: unknown; theirs: unknown }
export type Resolve = 'mine' | 'theirs';

const isObj = (v: unknown): v is Record<string, unknown> => v !== null && typeof v === 'object' && !Array.isArray(v);

/** 空とみなす値（未入力・未チェック）。保存前の古い文書に項目が無い場合と、空文字・false を同じに扱う */
const isEmpty = (v: unknown) => v === undefined || v === null || v === '' || v === false;

/** 比べるための形：空の値を除き、キーを並べ替える */
function canon(v: unknown): unknown {
  if (Array.isArray(v)) return v.map(canon);
  if (isObj(v)) {
    const out: Record<string, unknown> = {};
    for (const k of Object.keys(v).sort()) {
      const c = canon(v[k]);
      if (!isEmpty(c) && !(isObj(c) && Object.keys(c).length === 0)) out[k] = c;
    }
    return out;
  }
  return isEmpty(v) ? '' : v;
}

/** 意味として同じ値か（空の扱いとキーの順序を無視） */
export function sameValue(a: unknown, b: unknown): boolean {
  return JSON.stringify(canon(a)) === JSON.stringify(canon(b));
}

/**
 * base → mine で変わった項目の一覧。
 * オブジェクトはキーごと、配列は長さが同じなら要素ごとに比べる（長さが変わった配列は配列ごと 1 項目）。
 * exclude は先頭の名前（id・version・history など）。
 */
export function diffChanges(base: unknown, mine: unknown, exclude: readonly string[] = [], prefix = ''): FieldChange[] {
  if (isObj(base) && isObj(mine)) {
    const keys = new Set([...Object.keys(base), ...Object.keys(mine)]);
    const out: FieldChange[] = [];
    for (const k of keys) {
      if (!prefix && exclude.includes(k)) continue;
      out.push(...diffChanges(base[k], mine[k], exclude, prefix ? `${prefix}.${k}` : k));
    }
    return out;
  }
  if (Array.isArray(base) && Array.isArray(mine) && base.length === mine.length) {
    return base.flatMap((b, i) => diffChanges(b, mine[i], exclude, prefix ? `${prefix}.${i}` : String(i)));
  }
  if (!prefix || sameValue(base, mine)) return [];
  return [{ path: prefix, before: base, after: mine }];
}

export function getAt(obj: unknown, path: string): unknown {
  let cur: unknown = obj;
  for (const k of path.split('.')) {
    if (cur == null || typeof cur !== 'object') return undefined;
    cur = (cur as Record<string, unknown>)[k];
  }
  return cur;
}

/** 値を入れた新しいオブジェクトを返す（途中が無ければ作る。数字の名前は配列の番号） */
export function setAt<T>(obj: T, path: string, value: unknown): T {
  const keys = path.split('.');
  const rec = (cur: unknown, i: number): unknown => {
    const k = keys[i];
    const base: Record<string, unknown> | unknown[] = cur == null || typeof cur !== 'object' ? (/^\d+$/.test(k) ? [] : {}) : Array.isArray(cur) ? [...cur] : { ...(cur as object) };
    (base as Record<string, unknown>)[k] = i === keys.length - 1 ? value : rec((cur as Record<string, unknown> | undefined)?.[k], i + 1);
    return base;
  };
  return rec(obj, 0) as T;
}

export interface MergeOutcome<T> {
  merged: T;
  conflicts: Conflict[];
  /** 入れた項目の数（既に同じ値だった項目を除く） */
  applied: number;
}

/** 最新の文書（current）に変更を重ねる。resolve が無ければ衝突は入れずに conflicts で返す */
export function applyChanges<T>(current: T, changes: FieldChange[], resolve?: Resolve): MergeOutcome<T> {
  let merged = current;
  const conflicts: Conflict[] = [];
  let applied = 0;
  for (const c of changes) {
    const now = getAt(merged, c.path);
    if (sameValue(now, c.after)) continue;
    if (sameValue(now, c.before) || resolve === 'mine') {
      merged = setAt(merged, c.path, c.after);
      applied++;
    } else if (resolve !== 'theirs') {
      conflicts.push({ path: c.path, base: c.before, mine: c.after, theirs: now });
    }
  }
  return { merged, conflicts, applied };
}

/** 送られた変更の形を確かめる（パスは英数字・_・番号のみ。先頭が禁止の名前なら不可） */
export function checkChanges(changes: unknown, forbiddenTop: readonly string[]): string | null {
  if (!Array.isArray(changes)) return 'changes（変更した項目の一覧）が必要です';
  if (changes.length > 5000) return '変更した項目が多すぎます';
  for (const c of changes) {
    if (!isObj(c) || typeof c.path !== 'string' || !/^[A-Za-z0-9_]+(\.[A-Za-z0-9_]+)*$/.test(c.path)) return `項目のパスが不正です: ${String(isObj(c) ? c.path : c)}`;
    if (forbiddenTop.includes(c.path.split('.')[0]) || c.path.split('.').some((k) => ['__proto__', 'constructor', 'prototype'].includes(k))) return `この項目は変更できません: ${c.path}`;
  }
  return null;
}
