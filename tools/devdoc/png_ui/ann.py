import json
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
C={'in':'#546e7a','act':'#6d4c41','view':'#1565c0','save':'#e65100','sug':'#2e7d32','abn':'#c62828','chk':'#6a1b9a','mig':'#546e7a'}
D=json.load(open('cap/marks.json'))
def dashed(d,box,col,w):
    x0,y0,x1,y1=box; L=14;G=8
    for (a,b,c,e) in [(x0,y0,x1,y0),(x0,y1,x1,y1),(x0,y0,x0,y1),(x1,y0,x1,y1)]:
        n=int(max(abs(c-a),abs(e-b))//(L+G))+1
        for i in range(n):
            t0=i*(L+G)/max(1,max(abs(c-a),abs(e-b))); t1=min(1,(i*(L+G)+L)/max(1,max(abs(c-a),abs(e-b))))
            if t0>1: break
            d.line([a+(c-a)*t0,b+(e-b)*t0,a+(c-a)*t1,b+(e-b)*t1],fill=col,width=w)
def hexa(c,a): c=c.lstrip('#'); return tuple(int(c[i:i+2],16) for i in (0,2,4))+(a,)
for name,v in D.items():
    im=Image.open(f'cap/{name}.png').convert('RGBA'); s=im.width/v['w']
    ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    f=ImageFont.truetype(F,24)
    badges=[]
    for m in v['marks']:
        col=C[m['k']]
        for j,r in enumerate(m['r']):
            x,y,w,h=[t*s for t in r]; box=[max(4,x-3),max(4,y-3),min(im.width-5,x+w+3),min(im.height-5,y+h+3)]
            if m['k'] in('in','mig'): dashed(d,box,hexa(col,255),4)
            else:
                d.rectangle(box,fill=hexa(col,28)); d.rectangle(box,outline=hexa(col,255),width=5)
            if j==0:
                lab='入' if m['k']=='in' else ('操' if m['k']=='act' else str(m['n']))
                if m['k']=='mig': lab='移'
                if m['k']=='in' and j>0: continue
                badges.append((box[0],box[1],lab,col))
    for (bx,by,lab,col) in badges:
        R=21; cx=max(R+2,bx); cy=max(R+2,by)
        d.ellipse([cx-R,cy-R,cx+R,cy+R],fill=hexa(col,255),outline=(255,255,255,255),width=3)
        tw=d.textlength(lab,font=f); d.text((cx-tw/2,cy-16),lab,font=f,fill='white')
    Image.alpha_composite(im,ov).convert('RGB').save(f'cap/{name}_a.png')
print('ok')
