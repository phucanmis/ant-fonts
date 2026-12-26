from PIL import Image, ImageFont, ImageDraw
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
r=ROOT/'fonts'
im=Image.new('RGB',(1600,1100),'#f4f6f5');d=ImageDraw.Draw(im)
def font(n,s=48):return ImageFont.truetype(str(r/n),s)
def txt(x,y,s,f,fill='#16251d'):d.text((x,y),s,font=f,fill=fill)
F='AntSans/AntSans-Regular.ttf'; M='AntSansMono/AntSansMono-Regular.ttf'
txt(60,25,'Ant Sans · Vietnamese type specimen',font(F,58))
txt(60,115,'Aa Ăă Ââ Êê Ôô Ơơ Ưư Đđ',font(F,74))
txt(60,225,'ả ẻ ỉ ỏ ủ ỷ   ẩ ể ổ   ẳ ở ử',font(F,72))
txt(60,340,'Ấ Ầ Ẩ Ẫ Ậ   Ắ Ằ Ẳ Ẵ Ặ   Ớ Ờ Ở Ỡ Ợ',font(F,61))
txt(60,450,'Tiếng Việt • Cộng hòa xã hội chủ nghĩa Việt Nam',font(F,51))
txt(60,540,'Chữ đẹp, dễ đọc và nhất quán trên mọi ứng dụng.',font(F,46))
d.rounded_rectangle((50,650,1550,1060),radius=24,fill='#13201b')
txt(80,665,'Ant Sans Mono    |    Terminal',font(M,42),'#9de6b5')
txt(80,745,'$ ssh miller@green-desktop',font(M,41),'#e6f0eb')
txt(80,815,'I l 1 | 0 O o | 2 Z | 5 S | 8 B',font(M,41),'#e6f0eb')
txt(80,885,'Kết nối thành công. Ổ đĩa: 72%  ₫',font(M,41),'#e6f0eb')
txt(80,955,'ơ ư ỡ ự ấ ễ ậ ợ Ỷ Ữ Ệ Ắ Ỉ',font(M,41),'#e6f0eb')
im.save(ROOT/'qa/Preview.png')
