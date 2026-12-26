import sys,glob,json,numpy as np,scipy.ndimage as nd
sys.path.insert(0,glob.glob("pk/PB4*")[0]); from pb4studio.boundary import BoundaryConfig,BoundaryType,_land_boundary_cells
g=np.load("/home/claude/yongneup_nb/thesis_texture_geology/region_run/region.npz"); u=g["unit"]; ob=nd.find_objects(u+1); fo=[];fn=[]
for k in range(336):
    a,b=ob[k]; s=np.s_[a.start-1:a.stop+1,b.start-1:b.stop+1]; m=u[s]==k; t=g["trunk"][s]&m; z=g["dem"][s]; l,n=nd.label(m,np.ones((3,3)))
    E=np.zeros_like(m); 
    for r,c in _land_boundary_cells(m): E[r,c]=1
    my=m&~nd.binary_erosion(m,np.ones((3,3)))
    for q,lst in ((t,fo),(t&my,fn)):
        B=BoundaryConfig.all_closed(m.shape); C=[]
        for i in range(1,n+1):
            w=np.where(q&(l==i),z,np.inf); x=np.unravel_index(w.argmin(),w.shape)
            if np.isfinite(w[x]): C.append(tuple(map(int,x)))
        B.set_cells(C,BoundaryType.OPEN_FREE)
        if B.validate(m,require_component_outlet=True): lst.append(k)
print("옛 규칙에서 멈출 조각",len(fo),"새 규칙",fn); json.dump(fo,open("bad.json","w"))
