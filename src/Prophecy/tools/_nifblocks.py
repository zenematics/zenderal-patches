"""Minimal NIF (20.2.0.7 / BSVer 100) header + block splitter/rewriter. Blocks are opaque bytes; the header's size table is rewritten."""
import struct
class Nif:
    def __init__(self, data):
        d=data; i=d.index(b'\n')+1; self.head_text=d[:i]
        self.ver,=struct.unpack_from('<I',d,i); i+=4; self.endian=d[i]; i+=1; self.uv,=struct.unpack_from('<I',d,i); i+=4
        n,=struct.unpack_from('<I',d,i); i+=4; self.bsver,=struct.unpack_from('<I',d,i); i+=4
        self.export=[]
        for _ in range(3):
            l=d[i]; self.export.append(d[i+1:i+1+l]); i+=1+l
        if self.bsver>=130: l=d[i]; self.export.append(d[i+1:i+1+l]); i+=1+l
        nt,=struct.unpack_from('<H',d,i); i+=2; self.types=[]
        for _ in range(nt):
            l,=struct.unpack_from('<I',d,i); i+=4; self.types.append(d[i:i+l]); i+=l
        self.tidx=[struct.unpack_from('<H',d,i+2*k)[0] for k in range(n)]; i+=2*n
        sizes=[struct.unpack_from('<I',d,i+4*k)[0] for k in range(n)]; i+=4*n
        ns,=struct.unpack_from('<I',d,i); i+=4; self.maxlen,=struct.unpack_from('<I',d,i); i+=4; self.strings=[]
        for _ in range(ns):
            l,=struct.unpack_from('<I',d,i); i+=4; self.strings.append(d[i:i+l]); i+=l
        ng,=struct.unpack_from('<I',d,i); i+=4; self.groups=d[i:i+4*ng]; i+=4*ng
        self.blocks=[]
        for k in range(n): self.blocks.append(bytearray(d[i:i+sizes[k]])); i+=sizes[k]
        self.tail=d[i:]
    def type_of(self,k): return self.types[self.tidx[k]].decode()
    def dumps(self):
        o=bytearray(self.head_text); o+=struct.pack('<I',self.ver); o.append(self.endian); o+=struct.pack('<I',self.uv)
        o+=struct.pack('<I',len(self.blocks)); o+=struct.pack('<I',self.bsver)
        for e in self.export: o.append(len(e)); o+=e
        o+=struct.pack('<H',len(self.types))
        for t in self.types: o+=struct.pack('<I',len(t))+t
        for k in self.tidx: o+=struct.pack('<H',k)
        for b in self.blocks: o+=struct.pack('<I',len(b))
        o+=struct.pack('<I',len(self.strings)); o+=struct.pack('<I',max((len(s) for s in self.strings),default=0))
        for s in self.strings: o+=struct.pack('<I',len(s))+s
        o+=struct.pack('<I',len(self.groups)//4)+self.groups; 
        for b in self.blocks: o+=b
        o+=self.tail; return bytes(o)
def sized(b,i):
    l,=struct.unpack_from('<I',b,i); return b[i+4:i+4+l], i+4+l
