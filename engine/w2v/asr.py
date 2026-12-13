import numpy as np, onnxruntime as ort, json, subprocess, sys
V={v:k for k,v in json.load(open(__import__('os').path.join(__import__('os').path.dirname(__file__),'vocab.json'))).items()}
sess=ort.InferenceSession(__import__('os').path.join(__import__('os').path.dirname(__file__),'model_quantized.onnx'))
def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout,np.float32).copy()
def logits(x):
    out=[]; step=16000*20; pad=16000*2
    for s in range(0,len(x),step):
        a=max(0,s-pad); b=min(len(x),s+step+pad); seg=x[a:b]; seg=(seg-seg.mean())/(seg.std()+1e-7)
        lg=sess.run(None,{sess.get_inputs()[0].name:seg[None].astype(np.float32)})[0][0]
        fps=len(lg)/((b-a)/16000); i0=int(round((s-a)/16000*fps)); i1=i0+int(round(min(step,len(x)-s)/16000*fps))
        out.append(lg[i0:i1])
    return np.concatenate(out)
if __name__=="__main__":
    x=load(sys.argv[1]); lg=logits(x); np.save(sys.argv[2],lg)
    ids=lg.argmax(1); fr=len(x)/16000/len(lg)
    txt=[];prev=-1;words=[];cur='';t0=None
    for i,c in enumerate(ids):
        if c!=prev and c!=0:
            ch=V[c]
            if ch=='|':
                if cur: words.append((t0,i*fr,cur)); cur=''
            else:
                if not cur: t0=i*fr
                cur+=ch
        prev=c
    if cur: words.append((t0,len(ids)*fr,cur))
    print('frame',fr)
    print(' '.join('%s@%.2f'%(w,a) for a,b,w in words))
