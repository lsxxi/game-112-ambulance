import sys,time,pickle,os; sys.path.insert(0,'.'); t=time.time()
import importlib
SP,mod=sys.argv[-2:]
O=importlib.import_module(mod).build(); pickle.dump(O,open(f'{SP}/cache_{mod}.pkl','wb'),-1)
print('built %s %.1fs tris %d'%(mod,time.time()-t,sum(len(f) for M in O.values() for f in M.F)))
open(f'{SP}/ok_{mod}','w').write('1')
