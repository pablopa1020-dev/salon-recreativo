import os
H=os.path.dirname(os.path.abspath(__file__))
s=open(os.path.join(H,'game.html'),encoding='utf-8').read()
lib=open(os.path.join(H,'vendor/peerjs.min.js'),encoding='utf-8').read()
s=s.replace('/*@PEERJS@*/',lib)
import base64,json
b64=lambda f:'data:image/webp;base64,'+base64.b64encode(open(os.path.join(H,'img',f),'rb').read()).decode()
s=s.replace('/*@IMG3D@*/{pc:[]}',json.dumps({'pc':[b64('pc%d.webp'%i) for i in range(6)],'hero':b64('hero.webp')}))
open(os.path.join(H,'parchis.html'),'w',encoding='utf-8').write(s)
print('ok',len(s))
