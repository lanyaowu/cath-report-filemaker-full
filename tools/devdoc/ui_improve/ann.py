from PIL import Image, ImageDraw, ImageFont
O='/mnt/user-data/outputs/uiimp/img/'
font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',22)
def mark(d,box,n,col=(220,30,30)):
    d.rectangle(box,outline=col,width=4)
    x,y=box[0],box[1]
    d.ellipse((x-16,y-16,x+16,y+16),fill=col); d.text((x,y),str(n),fill='white',font=font,anchor='mm')
def crop(src,box,marks,out):
    im=Image.open(src).convert('RGB'); d=ImageDraw.Draw(im)
    for b,n in marks: mark(d,b,n)
    im.crop(box).save(O+out)
crop('10_changed.png',(150,35,1600,470),[((160,62,1240,150),1),((750,348,804,373),2),((930,232,986,302),3),((1030,232,1086,280),3),((1170,306,1226,331),3),((1506,4,1598,32),4),((618,372,830,397),5)],'f_cath.png')
crop('06_pt.png',(895,165,1600,400),[((905,197,1170,268),6)],'f_allergy.png')
# radios
a=Image.open('10_changed.png').convert('RGB').crop((885,555,1300,815)); b=Image.open('07_morph.png').convert('RGB').crop((168,320,590,580))
c=Image.new('RGB',(a.width+b.width+30,max(a.height,b.height)),'white'); c.paste(a,(0,0)); c.paste(b,(a.width+30,0))
d=ImageDraw.Draw(c)
mark(d,(52,2,150,22),1); mark(d,(62,176,192,198),2); mark(d,(a.width+30+255,5,a.width+30+335,28),3)
c.save(O+'f_radio.png')
crop('01_list.png',(150,35,1600,360),[((200,95,250,350),1),((1395,95,1480,350),2),((1480,95,1550,350),3),((1555,95,1590,350),4)],'f_list.png')
crop('03_cag.png',(160,360,700,845),[((428,372,525,836),1),((168,575,232,615),2),((645,372,693,836),3)],'f_cag.png')
crop('04_pci.png',(150,160,1600,205),[((160,168,1170,196),1)],'f_tabs.png')
crop('05_pw.png',(150,120,720,900),[((170,440,680,900),1)],'f_pw.png')
crop('09_guard.png',(300,200,1300,700),[((862,490,1003,522),1)],'f_guard.png')
