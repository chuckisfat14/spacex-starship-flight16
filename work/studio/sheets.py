from place import *
from PIL import Image,ImageDraw,ImageFont
def sheet(files,output,n=3,w=372,ratio=None):
    w=int(w)
    ar=ratio
    if not files:return
    if ar is None:
        with Image.open(files[0]) as im:ar=im.height/im.width
    h=int(w*ar)
    canvas=Image.new('RGB',(w*n,math.ceil(len(files)/n)*(h+19)),(14,22,29))
    g=ImageDraw.Draw(canvas)
    font=ImageFont.truetype("C:/Windows/Fonts/consola.ttf",14)
    for i,file in enumerate(files):
        with Image.open(file) as im:
            im.thumbnail((w,h))
            x=(i%n)*w;y=i//n*(h+19)
            canvas.paste(im,(x+(w-im.width)//2,y))
            g.text((x+6,y+h+1),file.stem,font=font,fill=(158,227,238))
    canvas.save(output)
if __name__=='__main__':
    for term in sys.argv[1:]:
        files=sorted((p/'footage').glob(term+'_*.png'),key=lambda file:float(file.stem.split('_')[-1]))
        print(term,len(files))
        sheet(files,p/('look_'+term+'.png'))
