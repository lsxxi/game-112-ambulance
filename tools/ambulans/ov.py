"""ov.py <cache dir> view : reference | 50% blend | model, same framing"""
import sys
from PIL import Image
SP,v=sys.argv[1:3]
OR={'S':((414,635),(660,290)),'F':((200,278),(320,370)),'R':((561,278),(320,370))}
(cx,cy),(w,h)=OR[v]; r=Image.open(f'{SP}/ref/4.png').crop((cx-w//2,cy-h//2,cx+w//2,cy+h//2)).resize((w*2,h*2),Image.LANCZOS); m=Image.open(f'{SP}/v_{v}.png').convert('RGB')
b=Image.blend(r,m,.5); L=[r,b,m]
o=Image.new('RGB',(w*2,h*6) if v=='S' else (w*6,h*2))
for i,q in enumerate(L): o.paste(q,(0,h*2*i) if v=='S' else (w*2*i,0))
o.save(f'{SP}/ov_{v}.png')
