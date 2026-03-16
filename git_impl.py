import hashlib,zlib,os,time
def hash_object(data,obj_type='blob'):
    header=f"{obj_type} {len(data)}\0".encode()
    full=header+data if isinstance(data,bytes) else header+data.encode()
    return hashlib.sha1(full).hexdigest()
def create_blob(content): return hash_object(content.encode() if isinstance(content,str) else content)
def create_tree(entries):
    data=b''
    for mode,name,sha in sorted(entries,key=lambda e:e[1]):
        data+=f"{mode} {name}\0".encode()+bytes.fromhex(sha)
    return hash_object(data,'tree')
def create_commit(tree_sha,parent,message,author="Test <test@test.com>"):
    ts=int(time.time())
    lines=[f"tree {tree_sha}"]
    if parent: lines.append(f"parent {parent}")
    lines+=[f"author {author} {ts} +0000",f"committer {author} {ts} +0000",'',message]
    return hash_object('\n'.join(lines).encode(),'commit')
class Repo:
    def __init__(self): self.objects={}; self.refs={'HEAD':None}; self.index={}
    def add(self,path,content):
        sha=create_blob(content); self.objects[sha]=content; self.index[path]=sha; return sha
    def commit(self,message):
        entries=[('100644',path,sha) for path,sha in self.index.items()]
        tree_sha=create_tree(entries); self.objects[tree_sha]=entries
        parent=self.refs['HEAD']
        commit_sha=create_commit(tree_sha,parent,message)
        self.objects[commit_sha]={'tree':tree_sha,'parent':parent,'message':message}
        self.refs['HEAD']=commit_sha; return commit_sha
    def log(self):
        commits=[]; sha=self.refs['HEAD']
        while sha and sha in self.objects:
            obj=self.objects[sha]
            if isinstance(obj,dict): commits.append((sha[:7],obj['message'])); sha=obj.get('parent')
            else: break
        return commits
if __name__=="__main__":
    repo=Repo()
    repo.add("hello.txt","Hello World")
    c1=repo.commit("Initial commit")
    repo.add("hello.txt","Hello World v2")
    repo.add("readme.md","# README")
    c2=repo.commit("Update files")
    log=repo.log()
    assert len(log)==2
    assert log[0][1]=="Update files"
    assert log[1][1]=="Initial commit"
    assert len(c1)==40 and len(c2)==40
    print(f"Git log: {log}")
    print("All tests passed!")
