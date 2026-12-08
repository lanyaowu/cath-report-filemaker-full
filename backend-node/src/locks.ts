/**
 * 編集中の記録（レポート × 入力画面ごとの編集ロック）。
 *  - 同じレポートの同じ入力画面は、同時に 1 人（1 つのタブ）だけが編集できる。
 *  - 画面は開いている間 30 秒ごとに更新する。更新が止まると LOCK_TTL_SEC（既定 90 秒）で切れる。
 *  - 取得は「_id ＝ レポート|画面」の 1 文書を条件付きで upsert するため、同時に取りに来ても 1 人だけが取れる。
 *  - 1 つの編集セッション（ブラウザのタブ）は 1 つのロックだけを持つ（別の画面・レポートを取ると前のロックは消す）。
 */
import type { Document, Filter } from 'mongodb';
import { coll } from './db.js';
import type { AuthUser } from './security.js';

export const LOCKS = 'edit_locks';
export const LOCK_TTL_SEC = Number(process.env.EDIT_LOCK_TTL_SEC ?? 90);

/** ロックの対象になる入力画面（一覧・集計は対象外）と、メッセージに出す名前 */
export const LOCK_SCREENS: Record<string, string> = {
  patient: '患者情報入力', cathRecord: 'カテ記録', cagLvg: 'CAG/LVG', restudy: 'Restudy', pci: 'PCI',
  pressureIvus: 'Pressure/IVUS', images: '画像', pcps: 'PCPS', conference: 'カンファレンス', mace: 'MACE',
};
/** 画面が編集するレポートのセクション（保存時の確認に使う。患者情報入力はレポートの外） */
export const SCREEN_SECTION: Record<string, string | null> = {
  patient: null, cathRecord: 'cathRecord', cagLvg: 'cagLvg', restudy: 'restudy', pci: 'pci',
  pressureIvus: 'pressureIvus', images: 'images', pcps: 'pcps', conference: 'conference', mace: 'mace',
};

export interface LockInfo { screen: string; username: string; displayName: string; since: string; expiresAt: string }

const keyOf = (reportId: string, screen: string) => `${reportId}|${screen}`;
const info = (d: Document): LockInfo => ({
  screen: String(d.screen), username: String(d.username ?? ''), displayName: String(d.displayName ?? d.username ?? ''),
  since: new Date(d.since).toISOString(), expiresAt: new Date(d.expiresAt).toISOString(),
});

/** 他の人が持っているときのメッセージ */
export function heldMessage(h: LockInfo, sameUser: boolean): string {
  const who = sameUser ? 'あなた（別のタブ・端末）' : `${h.displayName} さん`;
  return `${who}が「${LOCK_SCREENS[h.screen] ?? h.screen}」を編集中のため、この画面は編集できません（参照のみ）`;
}

export type AcquireResult = { ok: true; lock: LockInfo; others: LockInfo[] } | { ok: false; holder: LockInfo };

export async function acquireLock(reportId: string, screen: string, sessionId: string, user: AuthUser, now = new Date()): Promise<AcquireResult> {
  const _id = keyOf(reportId, screen);
  const c = coll(LOCKS);
  const existing = await c.findOne({ _id } as Filter<Document>);
  if (existing && existing.sessionId !== sessionId && new Date(existing.expiresAt) > now) return { ok: false, holder: info(existing) };
  const since = existing && existing.sessionId === sessionId ? new Date(existing.since) : now;
  const expiresAt = new Date(now.getTime() + LOCK_TTL_SEC * 1000);
  try {
    // 自分のロック、または期限切れのロックだけを書き換える。他の人が持っていれば _id の重複エラーになる
    await c.updateOne(
      { _id, $or: [{ sessionId }, { expiresAt: { $lte: now } }] } as Filter<Document>,
      { $set: { reportId, screen, sessionId, username: user.username, displayName: user.displayName, since, expiresAt } },
      { upsert: true },
    );
  } catch (e) {
    if ((e as { code?: number }).code !== 11000) throw e;
    const h = await c.findOne({ _id } as Filter<Document>);
    if (h) return { ok: false, holder: info(h) };
    throw e;
  }
  // このタブが前に持っていた別の画面・レポートのロックは外す
  await c.deleteMany({ sessionId, _id: { $ne: _id } } as Filter<Document>);
  const others = (await c.find({ reportId, _id: { $ne: _id }, expiresAt: { $gt: now } } as Filter<Document>).toArray()).map(info);
  return { ok: true, lock: info({ screen, username: user.username, displayName: user.displayName, since, expiresAt }), others };
}

export async function releaseLock(reportId: string, screen: string, sessionId: string) {
  await coll(LOCKS).deleteOne({ _id: keyOf(reportId, screen), sessionId } as Filter<Document>);
}

export async function listLocks(reportId: string, now = new Date()): Promise<LockInfo[]> {
  return (await coll(LOCKS).find({ reportId, expiresAt: { $gt: now } } as Filter<Document>).toArray()).map(info);
}

/** 保存のとき：その画面を他の編集セッションが持っていれば、持っている人を返す */
export async function lockHolder(reportId: string, screen: string, sessionId: string, now = new Date()): Promise<LockInfo | null> {
  const d = await coll(LOCKS).findOne({ _id: keyOf(reportId, screen) } as Filter<Document>);
  return d && d.sessionId !== sessionId && new Date(d.expiresAt) > now ? info(d) : null;
}
