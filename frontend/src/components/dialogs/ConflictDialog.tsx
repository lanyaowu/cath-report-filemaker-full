import { useApp } from '../../state/AppContext';
import { Btn, Modal } from '../common/ui';
import { pathLabel } from '../../audit/labels';

/** 衝突した値の表示（配列は件数、オブジェクトは中身を短く、空は（空）） */
function show(v: unknown): string {
  if (v === undefined || v === null || v === '' || v === false) return '（空）';
  if (v === true) return '✓';
  if (Array.isArray(v)) return `（${v.length} 件）`;
  if (typeof v === 'object') {
    const s = JSON.stringify(v);
    return s.length > 60 ? `${s.slice(0, 60)}…` : s;
  }
  return String(v);
}

/**
 * 同時編集：保存のとき、他の利用者が同じ項目を別の値に変えていた場合に、どちらの値を残すか選ぶ。
 * 衝突しなかった項目（自分・相手の別々の変更）は、どちらを選んでも両方とも保存される。
 */
export function ConflictDialog() {
  const app = useApp();
  const c = app.conflictState;
  if (!c) return null;
  return (
    <Modal
      title="同じ項目が他の利用者に変更されています"
      width={760}
      onClose={() => app.resolveConflict(null)}
      footer={
        <>
          <Btn kind="primary" onClick={() => app.resolveConflict('mine')}>自分の入力で保存</Btn>
          <Btn onClick={() => app.resolveConflict('theirs')}>相手の値を残して保存</Btn>
          <Btn kind="ghost" onClick={() => app.resolveConflict(null)}>キャンセル</Btn>
        </>
      }
    >
      <p>{c.message}</p>
      <p className="muted">ほかの変更（衝突していない項目）は、どちらを選んでも両方とも保存されます。「キャンセル」で保存をやめて入力に戻ります。</p>
      <table className="grid conflict-table">
        <thead>
          <tr>
            <th>項目</th>
            <th>開いた時</th>
            <th>相手の値（保存済み）</th>
            <th>自分の入力</th>
          </tr>
        </thead>
        <tbody>
          {c.items.map((x) => (
            <tr key={x.path}>
              <td>
                {pathLabel(x.path, c.target === 'patient' ? 'patient' : 'report')}
                <div className="muted small" data-no-i18n>{x.path}</div>
              </td>
              <td data-no-i18n>{show(x.base)}</td>
              <td className="cf-theirs" data-no-i18n>{show(x.theirs)}</td>
              <td className="cf-mine" data-no-i18n>{show(x.mine)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </Modal>
  );
}
