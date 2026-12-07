"""画面写真に番号付きの赤枠を描き、必要なら切り抜く"""
from PIL import Image, ImageDraw, ImageFont
S='/home/claude/shots/'; O='/home/claude/doc/img/'
F=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 22, index=0)
def ann(src, out, boxes, crop=None, scale=None):
    im=Image.open(S+src).convert('RGB'); d=ImageDraw.Draw(im)
    for i,(x0,y0,x1,y1,lab) in enumerate(boxes):
        d.rectangle([x0,y0,x1,y1], outline=(211,47,47), width=4)
        if lab:
            tw=d.textlength(lab,font=F); R=(crop[2] if crop else im.width); bx=max(crop[0] if crop else 0, min(x0, R-tw-20)); by=y0-30 if y0>34 else y1+4
            d.rounded_rectangle([bx,by,bx+tw+16,by+28], radius=6, fill=(211,47,47)); d.text((bx+8,by+1), lab, font=F, fill='white')
    if crop: im=im.crop(crop)
    if scale: im=im.resize((int(im.width*scale), int(im.height*scale)), Image.LANCZOS)
    im.save(O+out, optimize=True)
TOAST=(1100,830,1584,884)
ann('s01_B_open.png','f01_open.png',[(1240,40,1600,160,'① 同じレポートを 2 人が表示')], crop=(0,0,1600,620))
ann('s02_A_dirty.png','f02_dirty.png',[(255,321,515,344,'② 疾病を変更'),(1507,3,1597,32,'')], crop=(0,0,1600,470))
ann('s03_A_saved.png','f03_saved.png',[(1480,848,1584,884,'③ 保存しました（緑・2.2 秒）')], crop=(700,560,1600,900))
ann('s04_B_conflict.png','f04_conflict.png',[(255,367,535,406,'④ 治療方針を変更'),(1100,830,1584,884,'⑤ 409 赤トースト（5 秒）'),(1507,3,1597,32,'')])
ann('s05_B_navconfirm.png','f05_navconfirm.png',[])
ann('s06_B_yellow.png','f06_yellow.png',[(255,367,535,406,'⑦ キャンセル → 変更欄が黄色')], crop=(150,170,880,470))
ann('s07_B_reloaded.png','f07_reloaded.png',[(255,321,515,344,'⑧ A の変更が見える'),(255,367,535,406,'B の入力は消えた')], crop=(150,170,880,470))
ann('s08_B_resaved.png','f08_history.png',[(5,600,145,770,'⑨ 登録履歴')], crop=(0,380,560,900))
ann('s09_B_confirmed.png','f09_confirmed.png',[(18,440,132,512,'確定')], crop=(0,0,700,620))
ann('s10_A_conflict.png','f10_conflict.png',[TOAST+('秘書の保存も 409',)])
ann('s11_A_list_stale.png','f11_stale.png',[(1405,240,1480,262,'実際は「確定」')], crop=(150,40,1600,360))
ann('s12_A_locked.png','f12_locked.png',[(160,42,1592,68,'確定ロックの帯'),(18,470,132,512,'')], crop=(0,0,1600,560))
ann('s14_V_view.png','f14_view.png',[(160,42,1592,68,'閲覧のみ'),(1507,3,1597,32,'')], crop=(0,0,1600,330))
ann('p1_A_save1.png','f15_p1.png',[TOAST+('1 回目：レポートが 409（患者は保存済み）',)], crop=(800,780,1600,900))
ann('p2_A_save2.png','f16_p2.png',[TOAST+('2 回目：自分の患者保存と衝突',)], crop=(800,780,1600,900))
ann('l1_T2_saved.png','f17_local.png',[(1480,848,1584,884,'タブ 2：成功（タブ 1 の変更を上書き）')], crop=(800,780,1600,900))
ann('d1_double.png','f18_double.png',[(1480,848,1584,884,'2 回目の 409 は上書きされ見えない')], crop=(800,780,1600,900))
