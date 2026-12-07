import { can, PERMISSION_LABEL } from './security.js';
export const AUDIT = 'audit_log';
export const auditLog: any[] = [];
export async function audit(req: any, action: string, targetType = '', targetId = '', detail = '', changes?: any[]) {
  auditLog.push({ by: req.user?.displayName, action, targetType, targetId, detail, changeCount: changes?.length ?? 0, changes });
}
export const allow = (p: any) => (req: any, res: any, next: any) => (can(req.user, p) ? next() : res.status(403).json({ error: `この操作の権限がありません（${(PERMISSION_LABEL as any)[p]}）` }));
export const auditOut = (d: any) => d;
