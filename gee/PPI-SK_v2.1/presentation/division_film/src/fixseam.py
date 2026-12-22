import numpy as np
X0,Y1=254000,2730000
cs=(309780-X0)//20; rows=[(0,(Y1-2700000)//20),((Y1-2700000)//20,(Y1-2600040)//20),((Y1-2600040)//20,8200)]
for n in('green','dry'):
    a=np.load(f's2_{n}.npy').astype('float32'); print(n)
    base=np.load(f's2_{n}.npy')
    # tiles as [row][side]; reference = west middle; match offsets through adjoining strips (median, robust)
    def reg(r,s): return (slice(*rows[r]),slice(0,cs) if s==0 else slice(cs,5200))
    def off(A,B): return np.median(A,axis=(1,2))-np.median(B,axis=(1,2))
    w=25
    for r in range(3):
        L=a[:,rows[r][0]:rows[r][1],cs-w:cs]; R=a[:,rows[r][0]:rows[r][1],cs:cs+w]
        o=off(L,R); g=np.ones(4); print('E-W',r,o.round())
        a[(slice(None),)+reg(r,1)]+=o[:,None,None]
    for r,(p) in ((0,1),(2,1)):
        e=rows[0][1] if r==0 else rows[1][1]
        A=a[:,e:e+w] if r==0 else a[:,e-w:e]; Bb=a[:,e-w:e] if r==0 else a[:,e:e+w]
        o=off(A,Bb); print('N-S',r,o.round()); a[:,slice(*rows[r])]+=o[:,None,None]
    np.save(f's2_{n}_m.npy',np.clip(a,1,20000).astype('uint16'))
