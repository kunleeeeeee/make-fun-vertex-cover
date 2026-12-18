import os,sys
sys.setrecursionlimit(10000)

def max_clique_size(adj,n):
    # Tomita MCQ branch-and-bound on bitmasks; adj[i] excludes i
    best=[0]
    # greedy initial clique for a good lower bound;
    # bit_count() is the fast C popcount (vs. bin(x).count('1'))
    order=sorted(range(n),key=lambda x:-adj[x].bit_count())
    cand=(1<<n)-1 if n else 0
    size=0
    for v in order:
        if cand>>v&1:
            size+=1
            cand&=adj[v]
    best[0]=size
    def color_sort(P):
        verts=[];colors=[];color=0;p=P
        while p:
            color+=1
            q=p
            while q:
                lsb=q&-q;v=lsb.bit_length()-1
                verts.append(v);colors.append(color)
                p&=~lsb;q&=~lsb;q&=~adj[v]
        return verts,colors
    def expand(rsize,P):
        verts,colors=color_sort(P)
        for i in range(len(verts)-1,-1,-1):
            if rsize+colors[i]<=best[0]:
                return
            v=verts[i]
            newP=P&adj[v]
            if newP:
                expand(rsize+1,newP)
            elif rsize+1>best[0]:
                best[0]=rsize+1
            P&=~(1<<v)
    if n:
        expand(0,(1<<n)-1)
    return best[0]

def solve_one(n,edges):
    if n==0:
        return 0
    adj=[0]*n
    for u,v in edges:
        if u!=v and 0<=u<n and 0<=v<n:
            adj[u]|=1<<v
            adj[v]|=1<<u
    full=(1<<n)-1
    comp=[full&~adj[i]&~(1<<i) for i in range(n)]
    return n-max_clique_size(comp,n)

def solve_data(data):
    nums=list(map(int,data.split()))
    if not nums:
        return b''
    def parse(with_t):
        idx=0
        t=nums[0] if with_t else 1
        if with_t:
            idx=1
        graphs=[]
        for _ in range(t):
            if idx+1>=len(nums):
                return None
            n,m=nums[idx],nums[idx+1];idx+=2
            if n<0 or m<0 or idx+2*m>len(nums):
                return None
            edges=[]
            mx=-1
            for _ in range(m):
                u,v=nums[idx],nums[idx+1];idx+=2
                edges.append((u,v))
                if u>mx:mx=u
                if v>mx:mx=v
            if mx==n:  # 1-based
                edges=[(u-1,v-1) for u,v in edges]
            graphs.append((n,edges))
        if idx!=len(nums):
            return None
        return graphs
    graphs=parse(True)
    if graphs is None:
        graphs=parse(False)
    if graphs is None:
        # last resort: treat first number as T and parse greedily
        graphs=[]
        idx=1
        for _ in range(nums[0]):
            if idx+1>=len(nums):break
            n,m=nums[idx],nums[idx+1];idx+=2
            edges=[]
            for _ in range(m):
                if idx+1>=len(nums):break
                edges.append((nums[idx],nums[idx+1]));idx+=2
            if edges and max(max(u,v) for u,v in edges)==n:
                edges=[(u-1,v-1) for u,v in edges]
            graphs.append((n,edges))
    out=[str(solve_one(n,e)) for n,e in graphs]
    return ('\n'.join(out)+'\n').encode() if out else b''

def main():
    if len(sys.argv)>2:
        with open(sys.argv[1],'rb') as f:
            res=solve_data(f.read())
        with open(sys.argv[2],'wb') as f:
            f.write(res)
        return
    try:
        names=os.listdir('/input')
    except OSError:
        return
    os.makedirs('/output',exist_ok=True)
    for name in names:
        if name.endswith('.in'):
            with open('/input/'+name,'rb') as f:
                res=solve_data(f.read())
            with open('/output/'+name[:-3]+'.out','wb') as f:
                f.write(res)

if __name__=='__main__':
    main()
