# Centring check for green narration boxes: centre.py PNG...  Prints each line as (row, first cell, end cell) and flags a
# line whose gap to a neighbour at least as long differs by more than one letter on the two sides.
import sys
from PIL import Image
X0=17
def lines(path):
    im=Image.open(path).convert('RGB'); out=[]
    for r,y0 in enumerate((22,38,54,70)):
        xs=[x for x in range(8,250) for y in range(y0,y0+16) if (lambda p:p[1]>150 and p[0]<120 and p[2]<150)(im.getpixel((x,y)))]
        if xs: out.append((r+1,(min(xs)-X0)//8,(max(xs)-X0)//8+1))
    return out
def check(path):
    L=lines(path); flags=[]
    for i,(r,s,e) in enumerate(L):
        for j in (i-1,i+1):
            if 0<=j<len(L):
                r2,s2,e2=L[j]
                if e2-s2>=e-s:   # compare to a neighbour at least as long
                    left=s-s2; right=e2-e
                    if abs(left-right)>1: flags.append('row %d: %d left / %d right of row %d'%(r,left,right,r2))
    return L,flags
if __name__=='__main__':
    for p in sys.argv[1:]: print(p.split('/')[-1],*check(p))
