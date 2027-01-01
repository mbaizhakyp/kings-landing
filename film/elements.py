import numpy as np
def groups(vn,edges):
    # Our meshes are made from contiguous components.
    start=edges.min(1);end=edges.max(1)
    cross=np.bincount(start,minlength=vn)-np.bincount(end,minlength=vn)
    boundary=np.flatnonzero(np.cumsum(cross)==0)+1
    return np.column_stack((np.r_[0,boundary[:-1]],boundary))
if __name__=='__main__':
    import sys
    data=np.load('film/wardrobe.npz')
    for name in sys.argv[1:]:
        x=data[name];g=groups(len(x),data[name+'edges']);print(name,x.shape,len(g))
        from collections import Counter
        print(Counter(np.diff(g).ravel().tolist()).most_common(12))
        for i,(a,b) in enumerate(g):
            pts=x[a:b];length=b-a
            if name.startswith('Civilian') and not (i<21 or length>270 or length in (26,51)):continue
            if not name.startswith('Civilian') and i>7:break
            print('%3d %5d %4d  '%(i,a,length),' '.join('%+.3f'%v for v in pts.mean(0)),'   ',' '.join('%+.2f'%v for v in np.r_[pts[:,2].min(),pts[:,2].max()]))
