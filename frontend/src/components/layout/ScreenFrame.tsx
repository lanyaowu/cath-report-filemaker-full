import { useApp } from '../../state/AppContext';
import type { ReactNode } from 'react';
import { PatientHeader } from './PatientHeader';
import { useForm } from '../../form/FormContext';
import { screenLabel, type ScreenKey } from '../../state/screens';
import { fmtDateTime } from '../../utils/date';

export function ScreenFrame({ headerExtra, children }: { headerExtra?: ReactNode; children: ReactNode }) {
  const f = useForm();
  const app = useApp();
  const lk = app.lock;
  const blocked = lk?.status === 'blocked';
  return (
    <div className="screen">
      {f.readOnly && (
        <div className="lock-banner">
          {app.draft?.report.status === '確定'
            ? '🔒 このレポートは「確定」済みのため編集できません。修正する場合はサイドメニューの「確定」をクリックして「入力中」に戻してください。'
            : blocked
              ? `🔒 ${lk!.message}${lk!.holder?.since ? `（${fmtDateTime(lk!.holder.since)} から）` : ''}。編集が終わると自動で編集できるようになります。`
              : app.user || !app.authRequired
                ? '🔒 閲覧のみの権限のため編集できません。'
                : '🔒 ログインが必要です。ログインすると編集・保存できます（入力内容は残っています）。'}
        </div>
      )}
      {lk?.status === 'held' && lk.others.length > 0 && (
        <div className="coedit-banner">
          👥 このレポートを同時に編集中：
          {lk.others.map((o, i) => (
            <span key={i} className="coedit-who">
              <span data-no-i18n>{o.displayName}</span>
              <span className="coedit-scr">{screenLabel(o.screen as ScreenKey)}</span>
            </span>
          ))}
          <span className="muted">― 別の画面の変更は、保存のときに自動でマージされます</span>
        </div>
      )}
      <PatientHeader extra={headerExtra} />
      <div className="screen-body">{children}</div>
    </div>
  );
}
