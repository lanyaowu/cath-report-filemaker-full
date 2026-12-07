import { test } from 'node:test';
import assert from 'node:assert/strict';
import { applyChanges, checkChanges, diffChanges, sameValue } from '../src/utils/merge';

const base = () => ({
  id: 'rp-1', version: 3, status: '入力中', history: [{ at: 't0', by: 'A', action: '新規作成' }],
  header: { registrant: '', cineNo: 'C-1' },
  cathRecord: { exam: { disease: 'AMI', diagnosis: 'AMI' }, flags: { ccu: false } },
  pci: { lesions: [{ target: '#6', pre: '90' }], memo: '' },
});

test('マージ：変わった項目だけを取り出す（除外する名前・配列は要素ごと）', () => {
  const a = base();
  const b = { ...base(), version: 4, history: [], cathRecord: { exam: { disease: 'AMI（下壁）', diagnosis: 'AMI' }, flags: { ccu: true } } };
  b.pci.lesions[0].pre = '99';
  const ch = diffChanges(a, b, ['id', 'version', 'history']);
  assert.deepEqual(ch.map((c) => c.path).sort(), ['cathRecord.exam.disease', 'cathRecord.flags.ccu', 'pci.lesions.0.pre']);
  assert.deepEqual(ch.find((c) => c.path === 'pci.lesions.0.pre'), { path: 'pci.lesions.0.pre', before: '90', after: '99' });
});

test('マージ：長さが変わった配列は配列ごと 1 項目', () => {
  const a = base();
  const b = base();
  b.pci.lesions.push({ target: '#7', pre: '75' });
  assert.deepEqual(diffChanges(a, b).map((c) => c.path), ['pci.lesions']);
});

test('マージ：空文字・false・項目なしは同じとみなす', () => {
  assert.equal(sameValue('', undefined), true);
  assert.equal(sameValue(false, null), true);
  assert.equal(sameValue({ a: '', b: { c: false } }, {}), true);
  assert.equal(sameValue('0', ''), false);
  assert.deepEqual(diffChanges({ x: { y: '' } }, { x: {} }), []);
});

test('マージ：別の画面の変更は両方残る', () => {
  const open = base();
  // 相手（CAG ではなく PCI 画面）が先に保存
  const latest = { ...base(), version: 4, pci: { lesions: [{ target: '#6', pre: '99' }], memo: '相手' } };
  // 自分（カテ記録）が変えた項目
  const mine = { ...base(), cathRecord: { exam: { disease: 'AMI（下壁）', diagnosis: 'AMI' }, flags: { ccu: false } } };
  const r = applyChanges(latest, diffChanges(open, mine, ['version', 'history']));
  assert.equal(r.conflicts.length, 0);
  assert.equal(r.applied, 1);
  assert.equal(r.merged.cathRecord.exam.disease, 'AMI（下壁）');
  assert.equal(r.merged.pci.memo, '相手');
  assert.equal(r.merged.pci.lesions[0].pre, '99');
});

test('マージ：同じ項目を別の値に変えていたら衝突。resolve で自分・相手を選べる', () => {
  const open = base();
  const latest = { ...base(), header: { registrant: '佐藤', cineNo: 'C-1' } };
  const mine = { ...base(), header: { registrant: '山田', cineNo: 'C-2' } };
  const ch = diffChanges(open, mine);
  const r = applyChanges(latest, ch);
  assert.deepEqual(r.conflicts, [{ path: 'header.registrant', base: '', mine: '山田', theirs: '佐藤' }]);
  assert.equal(r.merged.header.cineNo, 'C-2', '衝突しない項目は入る');
  assert.equal(r.merged.header.registrant, '佐藤', '衝突した項目は入れない');
  assert.equal(applyChanges(latest, ch, 'mine').merged.header.registrant, '山田');
  const t = applyChanges(latest, ch, 'theirs');
  assert.equal(t.merged.header.registrant, '佐藤');
  assert.equal(t.conflicts.length, 0);
});

test('マージ：相手も同じ値に変えていれば衝突しない', () => {
  const open = base();
  const latest = { ...base(), header: { registrant: '山田', cineNo: 'C-1' } };
  const mine = { ...base(), header: { registrant: '山田', cineNo: 'C-1' } };
  const r = applyChanges(latest, diffChanges(open, mine));
  assert.equal(r.conflicts.length, 0);
  assert.equal(r.applied, 0);
});

test('マージ：変更の形の確認（禁止の名前・不正なパス）', () => {
  assert.equal(checkChanges([{ path: 'pci.lesions.0.pre', before: '', after: '1' }], ['id', 'version', 'history']), null);
  assert.match(String(checkChanges([{ path: 'version', before: 1, after: 9 }], ['version'])), /変更できません/);
  assert.match(String(checkChanges([{ path: 'history.0.by' }], ['history'])), /変更できません/);
  assert.match(String(checkChanges([{ path: 'a.__proto__.x' }], [])), /変更できません/);
  assert.match(String(checkChanges([{ path: 'a..b' }], [])), /不正/);
  assert.match(String(checkChanges('x', [])), /必要/);
});

test('マージ：画面の取り込み（開いた後に他の人が保存した内容に、自分の未保存の変更を重ねる）', async () => {
  const { createEmptyReport, normalizeReport } = await import('../src/model/defaults');
  const open = createEmptyReport('pt-1');
  const latest = normalizeReport(JSON.parse(JSON.stringify(open)));
  latest.pci.lesions[0].target = '#7'; // 相手：PCI 画面
  const mine = normalizeReport(JSON.parse(JSON.stringify(open)));
  mine.header.cineNo = 'C-9'; // 自分：カテ記録（ヘッダ）
  const r = applyChanges(latest, diffChanges(open, mine, ['id', 'version', 'createdAt', 'updatedAt', 'history']), 'mine');
  assert.equal(r.merged.pci.lesions[0].target, '#7');
  assert.equal(r.merged.header.cineNo, 'C-9');
  assert.deepEqual(diffChanges(open, normalizeReport(JSON.parse(JSON.stringify(open)))), [], '読み直しただけでは変更なし');
});
