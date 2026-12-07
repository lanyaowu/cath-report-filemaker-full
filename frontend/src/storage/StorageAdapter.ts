import type { CathReport, Masters, Patient } from '../types/model';
import type { AuditEntry, AuditQuery } from '../audit/model';
import type { OptionCategory } from '../model/optionMaster';
import type { Conflict, FieldChange, Resolve } from '../utils/merge';

export type StorageKind = 'local' | 'remote';

/** 編集中の人（レポート × 入力画面ごとの編集ロック） */
export interface EditLockInfo { screen: string; username: string; displayName: string; since: string; expiresAt?: string }
/** ロックを取った結果。取れなければ持っている人とメッセージ */
export type LockResult =
  | { ok: true; version?: number; others: EditLockInfo[]; ttlSec?: number }
  | { ok: false; holder: EditLockInfo; message: string };

/** 変わった項目だけを保存（マージ）する依頼 */
export interface MergeRequest {
  /** 開いた時の版 */
  baseVersion: number;
  changes: FieldChange[];
  /** 同じ項目を他の人が別の値に変えていたとき：mine＝自分の値、theirs＝相手の値を残す（無ければ衝突を返す） */
  resolve?: Resolve;
  /** 保存した画面と編集セッション（他の人がその画面を編集中なら保存しない） */
  screen?: string;
  sessionId?: string;
  /** 登録履歴に残す操作名（例：保存（カテ記録）） */
  history?: { action: string };
}
export type MergeResult<T> =
  | { ok: true; saved: T; baseVersion: number; mergedWith: number }
  | { ok: false; conflicts: Conflict[]; version: number; message: string };

/**
 * 永続化の抽象。LocalStorage 版と Remote(REST→MongoDB) 版を同一インターフェースで切替える。
 * Remote の REST API 仕様は Node 版 / Spring Boot 版バックエンドで共通（docs/api.md 参照）。
 */
export interface StorageAdapter {
  readonly kind: StorageKind;
  listPatients(): Promise<Patient[]>;
  getPatient(id: string): Promise<Patient | null>;
  savePatient(p: Patient): Promise<Patient>;
  deletePatient(id: string): Promise<void>;
  listReports(): Promise<CathReport[]>;
  getReport(id: string): Promise<CathReport | null>;
  saveReport(r: CathReport): Promise<CathReport>;
  deleteReport(id: string): Promise<void>;
  getMasters(): Promise<Masters>;
  saveMasters(m: Masters): Promise<Masters>;
  /** 選択値マスタ（保存済みのカテゴリ。サーバーが未対応・未保存なら null → プログラムの初期値を使う） */
  getOptionMasters(): Promise<OptionCategory[] | null>;
  /** 選択値マスタの 1 カテゴリを保存（version が保存時と違えばエラー） */
  saveOptionCategory(c: OptionCategory): Promise<OptionCategory>;
  /** サンプルデータを投入（既存データは置換） */
  resetWithSample(): Promise<void>;
  /** 監査ログの検索（新しい順。管理者のみ） */
  listAudit(q: AuditQuery): Promise<AuditEntry[]>;
  /** レポートの変更履歴（そのレポートと患者の作成・削除と、項目が変わった更新。変わった項目つき。新しい順） */
  reportHistory(reportId: string): Promise<AuditEntry[]>;
  // ---- 同時編集
  /** 入力画面の編集ロックを取る・延長する（同じレポートの同じ画面は同時に 1 人だけ） */
  acquireLock(reportId: string, screen: string, sessionId: string): Promise<LockResult>;
  /** 編集ロックを外す（keepalive：ページを閉じる時にも送り切る） */
  releaseLock(reportId: string, screen: string, sessionId: string, keepalive?: boolean): Promise<void>;
  /** 変わった項目だけを最新のレポートに重ねて保存する */
  mergeReport(id: string, req: MergeRequest): Promise<MergeResult<CathReport>>;
  /** 変わった項目だけを最新の患者に重ねて保存する */
  mergePatient(id: string, req: MergeRequest): Promise<MergeResult<Patient>>;
}
