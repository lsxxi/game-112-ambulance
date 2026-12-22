"""grid.py SP out cols width view...  : contact sheet of renders"""
import sys; from PIL import Image
SP,out,cols,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); I=[]
for v in sys.argv[5:]:
    a=Image.open((f'{SP}/{v}.png' if v[:2] in ('g_','t_') else f'{SP}/v_{v}.png')).convert('RGB'); I.append(a.resize((w,int(a.height*w/a.width)),3))
h=max(i.height for i in I); o=Image.new('RGB',(w*cols,h*((len(I)+cols-1)//cols)))
for k,i in enumerate(I): o.paste(i,(w*(k%cols),h*(k//cols)))
o.save(f'{SP}/{out}.png')
