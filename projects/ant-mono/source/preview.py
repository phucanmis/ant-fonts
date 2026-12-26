from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
src=ROOT/'source/upstream/JetBrainsMono-Variable.ttf';reg=ROOT/'fonts/static/AntMono-Regular.ttf';med=ROOT/'fonts/static/AntMono-Medium.ttf';bold=ROOT/'fonts/static/AntMono-Bold.ttf';it=ROOT/'fonts/static/AntMono-Italic.ttf'
def f(p,s):return ImageFont.truetype(str(p),s)
im=Image.new('RGB',(1600,1190),'#f2f5f2');d=ImageDraw.Draw(im)
ui_path=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
if not ui_path.exists():ui_path=reg
def ui(s):return f(ui_path,s)
def t(x,y,s,font,fill='#192b22'):d.text((x,y),s,font=font,fill=fill)
t(52,30,'Ant Mono',f(med,75))
t(53,135,'JetBrains Mono skeleton · softer geometric terminals · full Vietnamese',ui(25),'#4f695b')
d.line((52,187,1548,187),fill='#cad7ce',width=2)
for x,p,label in [(52,src,'Original — JetBrains Mono'),(815,reg,'New — Ant Mono')]:
 t(x,204,label,ui(24),'#4e685b')
 t(x,245,'AaEfHkl12',f(p,112))
 t(x,400,'O0o .:g Đ',f(p,100))
 t(x,535,'Ấ ễ ỡ ự Ỉ ₀ ₫',f(p,78))
d.line((785,206,785,641),fill='#cad7ce',width=2)
d.rounded_rectangle((52,665,1548,1145),radius=24,fill='#15221c')
# Terminal header / window controls
for i,c in enumerate(['#e28e85','#d8b970','#80ca9a']):d.ellipse((76+i*24,691,90+i*24,705),fill=c)
t(670,683,'ANT MONO  /  400',f(med,22),'#94ad9b')
d.line((76,726,1524,726),fill='#35483d',width=1)
t(80,747,'miller@green-desktop:~$',f(med,32),'#9ce0b3')
t(543,747,'ssh ant-server',f(reg,32),'#deeee2')
t(80,800,'Kết nối thành công. Ổ đĩa khả dụng: 72%.',f(reg,30),'#deeee2')
t(80,855,'const ok = (cpu >= 0 && ram !== null) => true;',f(reg,31),'#deeee2')
t(80,910,'I l 1 | O 0 o | { } [ ] ( )  ; : / \\',f(reg,30),'#deeee2')
t(80,967,'┌──────────────┐',f(reg,24),'#82bc95')
t(80,997,'│ STATUS  OK   │',f(reg,24),'#82bc95')
t(80,1027,'└──────────────┘',f(reg,24),'#82bc95')
t(610,977,'Regular 400 · Medium 500 · Bold 700',f(bold,25),'#c8e7d0')
t(610,1017,'Nghiêng — Việt hóa đầy đủ dấu.',f(it,25),'#a6cbb1')
t(80,1090,'$',f(med,28),'#9ce0b3');d.rounded_rectangle((105,1095,121,1123),radius=2,fill='#9ce0b3')
im.save(ROOT/'qa/Preview.png')
