"""Parse the Tinkercad OBJ of the mini arcade into per-object, per-colour triangle sets."""
import numpy as np, collections
def load(path):
    V=[]; faces=collections.defaultdict(list); cur_o=None; cur_c=None
    for line in open(path):
        if line.startswith('v '): V.append(tuple(map(float,line.split()[1:4])))
        elif line.startswith('o '): cur_o=line.split()[1]
        elif line.startswith('g '): cur_c=line.split()[1].rsplit('_',1)[1]
        elif line.startswith('f '):
            idx=[int(t.split('/')[0])-1 for t in line.split()[1:]]
            for k in range(1,len(idx)-1): faces[(cur_o,cur_c)].append((idx[0],idx[k],idx[k+1]))
    return np.array(V), {k:np.array(v) for k,v in faces.items()}
