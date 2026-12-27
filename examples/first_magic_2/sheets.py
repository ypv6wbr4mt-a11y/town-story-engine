import glob,sys
from PIL import Image,ImageDraw
W="bounce/clips/first_magic_2/web/";c=8;L=[f for p in sys.argv[2:] for f in sorted(glob.glob(W+"look_"+p+"/*.jpg"))];s=Image.new("RGB",(240*c,427*-(-len(L)//c)))
for i,f in enumerate(L):
    m=Image.open(f).resize((240,427));ImageDraw.Draw(m).text((5,5),f.split("look_")[1][:-4],fill="yellow");s.paste(m,(i%c*240,i//c*427))
s.save(sys.argv[1],quality=88)
