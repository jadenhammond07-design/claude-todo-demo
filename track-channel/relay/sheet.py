import json,sys
sys.argv=['x']; import render as R
from PIL import Image
fr=[];labs=[]
for st,sc,en in R.SCN:
    fr.append(int((st+min(2.6,(en-st)*0.75))*30))
fr+= [int((c['t']+0.5)*30) for c in R.cards[:1]]
ims=[Image.fromarray(R.frame(f,False)).resize((480,270)) for f in fr]
for k in range(0,len(ims),36):
    S=Image.new('RGB',(480*6,270*6))
    for j,im in enumerate(ims[k:k+36]): S.paste(im,((j%6)*480,(j//6)*270))
    S.save(f'/tmp/claude-0/-home-user-claude-todo-demo/e7dfaa4e-9e27-516a-93ee-6374e60d26a1/scratchpad/rs{k//36}.jpg',quality=80)
print(len(ims))
