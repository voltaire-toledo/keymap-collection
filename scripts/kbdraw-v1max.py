import sys, re
U=10
W=[[10]*15,
   [10]*13+[20,10],
   [15]+[10]*12+[15,10],
   [18]+[10]*11+[22,10],
   [22]+[10]*10+[18,10],
   [12,12,12,64,10,10,10,10,10,10]]
H=4  # rows per key incl top border
def L(*a):
    a=list(a)+['']*3; return a[:3]
num_sh='! @ # $ % ^ & * ( )'.split()
base={}
def put(d,r,c,v): d[(r,c)]=L(*v) if isinstance(v,tuple) else L('',v,'')
def mk_base():
    d={}
    put(d,0,0,'Esc')
    for i in range(12): put(d,0,i+1,f'F{i+1}')
    put(d,0,13,'Del'); put(d,0,14,('KNOB','Mute','Vol ±'))
    put(d,1,0,('~','`'))
    for i in range(10): put(d,1,i+1,(num_sh[i],str((i+1)%10)))
    put(d,1,11,('_','-')); put(d,1,12,('+','=')); put(d,1,13,'BKSP'); put(d,1,14,'PrtSc')
    for i,ch in enumerate('QWERTYUIOP'): put(d,2,i+1,ch)
    put(d,2,11,('{','[')); put(d,2,12,('}',']')); put(d,2,13,('|','\\')); put(d,2,14,'Ins')
    for i,ch in enumerate('ASDFGHJKL'): put(d,3,i+1,ch)
    put(d,3,10,(':',';')); put(d,3,11,('"',"'")); put(d,3,12,'RETURN'); put(d,3,13,'F17')
    put(d,4,0,'L_SHIFT')
    for i,ch in enumerate('ZXCVBNM'): put(d,4,i+1,ch)
    put(d,4,8,('<',',')); put(d,4,9,('>','.')); put(d,4,10,('?','/')); put(d,4,11,'R_SHIFT'); put(d,4,12,'↑')
    for i,v in enumerate(['L_CTRL','L_GUI','L_ALT','SPACE','R_ALT','MO(3)','R_CTRL','←','↓','→']): put(d,5,i,v)
    put(d,5,5,('','Fn','MO(3)'))
    return d
B=mk_base()
def layer(over, trans=True):
    d={} if trans else dict(B)
    for k,v in over.items():
        r,c=k; put(d,r,c,v)
    return d
H_=('','■ HELD','')
layers={}
o={(2,0):('TAP: Tab','','HOLD: ✦HYPR'),(3,0):('TAP: Esc','','HOLD: MO(4)'),
   (4,1):('TAP=Z','HLD=','MO(6)'),(5,3):('TAP: SPACE','','HOLD: MO(5) NAV'),(5,4):('','MEH','⌃⇧⌥')}
for i,(ch,m) in enumerate(zip('ASDFGHJKL',['L_CTRL','L_GUI','L_ALT','L_SHIFT','MO(2)','MO(2)','R_SHIFT','R_ALT','R_GUI'])):
    o[(3,i+1)]=(f'TAP={ch}','HLD=',m)
o[(3,10)]=('TAP=;/:','HLD=','R_CTRL')
layers[0]=layer(o,False)
layers[1]=layer({(0,14):('KNOB','','Zoom ±'),
 **{(2,i):v for i,v in enumerate('` ! @ # $ % ^ & *'.split())},
 (2,9):('_','-'),(2,10):('+','='),(2,11):'{',(2,12):'}',(2,13):'|',
 (3,0):'~',(3,1):('TAP <','CTRL','2× <>'),(3,2):('TAP [','GUI','2× []'),
 (3,3):('TAP {','ALT','2× {}'),(3,4):('TAP (','SHIFT','2× ()'),(3,5):H_,(3,6):H_,
 (3,7):('','TAP )','2× ()'),(3,8):('','TAP }','2× {}'),(3,9):('','TAP ]','2× []'),
 (3,10):('','TAP >','2× <>'),(3,11):"'",(4,7):'M',
 (4,8):('TAP <','⇧ >'),(4,9):('TAP </','⇧ >','2× </>'),(4,10):'\\',(5,3):'CAPS WORD'})
layers[2]=layer({(0,14):('KNOB','','Word ±'),(1,7):'NumLk',(1,8):'/',(1,9):'*',(1,10):'-',(1,13):'BKSP',
 (2,7):'7',(2,8):'8',(2,9):'9',(2,10):'+',(3,0):H_,(3,1):'CTRL',(3,2):'GUI',(3,3):'ALT',(3,4):'SHIFT',(3,6):'Tab',
 (3,7):'4',(3,8):'5',(3,9):'6',(3,10):',',(3,11):'=',(3,12):'KP ENTER',(4,7):'1',(4,8):'2',(4,9):'3',(4,10):'.',(5,3):'0'})
layers[3]=layer({(0,14):('KNOB','','Sel ±'),(2,1):'Alt+F4',(2,2):'Ctrl+W',(2,7):'Del',(2,8):'↑',(2,9):'Bksp',
 (3,1):'CTRL',(3,2):'GUI',(3,3):'ALT',(3,4):'SHIFT',(3,5):'Space',(3,6):'Home',(3,7):'←',(3,8):'↓',(3,9):'→',(3,10):'End',
 (4,1):'Undo',(4,2):'Cut',(4,3):'Copy',(4,4):'Paste',(4,5):'Redo',(4,6):'PgUp',(4,7):'PgDn',(4,8):'Tab ←',(4,9):'Tab →',(5,3):H_})
bx={}
for i,v in enumerate('– — … • ¶ § ░ ▒ ▓ █ ▄ ▀'.split()): bx[(1,i+1)]=v
for i,v in enumerate('⊞ ≤ ≥ ≠ ® ✦'.split()): bx[(2,i)]=v
for i,v in enumerate('← ↓ ↑ →'.split(), start=1): bx[(3,i)]=v
bx[(2,6)]='▌'
bx.update({(3,0):'⌘',(3,6):'▐'})
for r,c0,s,d in [(2,7,'┌┬┐─','╔╦╗═'),(3,7,'├┼┤│','╠╬╣║'),(4,7,'└┴┘','╚╩╝')]:
    for j,(a,b) in enumerate(zip(s,d)): bx[(r,c0+j)]=(f'⇧ {b}',a,'')
bx.update({(4,1):H_,(4,2):'°',(4,3):'©',(4,4):'±',(4,5):'÷',(4,6):'×',(4,10):H_})
for k,(v,f) in {(2,11):('╭','F21'),(2,12):('╮','F22'),(3,11):('╰','F23'),(3,12):('╯','F24')}.items(): bx[k]=(f'⇧{f}→AHK',v,'')
layers[4]=layer(bx)
g={(0,0):('','Esc','● red'),(2,0):'Tab',(3,0):'Caps',(4,1):'Z',(5,3):'SPACE',(5,4):'R_ALT'}
for i,ch in enumerate('ASDFGHJKL'): g[(3,i+1)]=ch
g[(3,10)]=(':',';')
layers[5]=layer(g,False)
f={(0,0):('','GAME','TG(1)'),(0,14):('RGB on','','RGB ±')}
for i,v in enumerate(['Bright-','Bright+','TaskView','Explorer','RGB-','RGB+','Prev','Play','Next','Mute','Vol-','Vol+']): f[(0,i+1)]=v
for i,v in enumerate(['BT1','BT2','BT3','2.4G']): f[(1,i+1)]=('tap/hold',v,'')
f.update({(2,0):'RGB TOG',(2,1):'Mode',(2,2):'Hue+',(2,3):'Sat+',(2,4):'Spd+',(3,0):('','NUM','LOCK'),(4,5):'Battery',
 (5,1):('HOLD 3s','+ALT','SWAP'),(5,2):('HOLD 3s','+GUI','SWAP'),(0,13):('','','✱ blinks'),(5,5):H_})
layers[7]=layer(f)

# ---- template renderer: every layer is drawn into the hand-made Base diagram ----
R=lambda line,cols: [(line+i,c) for i,c in zip((0,1,2),cols)]
def slots():
    m={}
    row0=[1,13,23,33,43,55,65,75,85,97,107,117,127,140]
    for c,x in enumerate(row0): m[(0,c)]=[(1,x),(2,x),(3,x)]
    for c,x in enumerate([1+10*i for i in range(13)]+[131]): m[(1,c)]=[(5,x),(6,x),(7,x)]
    m[(1,14)]=[None,(6,152),(7,152)]
    for c,x in enumerate([1]+[16+10*i for i in range(12)]+[136,152]): m[(2,c)]=[(9,x),(10,x),(11,x)]
    for c,x in enumerate([1]+[19+10*i for i in range(11)]+[129]): m[(3,c)]=[(13,x),(14,x),(15,x)]
    m[(3,13)]=[(13,152),(14,152),None]
    for c,x in enumerate([1]+[23+10*i for i in range(10)]+[123]): m[(4,c)]=[(17,x),(18,x),(19,x)]
    m[(4,12)]=[(18,144),(19,144),(20,144)]
    for c,x in enumerate([1,13,25,37,101,111,121]): m[(5,c)]=[(21,x),(22,x),(23,x)]
    for c,x in zip((7,8,9),(135,144,153)): m[(5,c)]=[(22,x),(23,x),(24,x)]
    return m
SLOTS=slots()
def put_text(line,start,text):
    end=line.index('│',start); w=end-start
    t=text.center(w)[:w]
    return line[:start]+t+line[end:]
def knob(lines,lab):
    top=lab[0] if lab[0]!='KNOB' else ''
    for i,t in ((1,top),(3,lab[2])):
        l=lines[i]; a=l.rindex('╯' if i==1 else '╮')+1; b=l.rindex('╰' if i==1 else '╭'); w=b-a
        lines[i]=l[:a]+t.center(w)[:w]+l[b:]
    l=lines[2]; a=l.rindex('│',0,len(l)-1); s0=l.rindex('│',0,a)+1
    lines[2]=put_text(l,s0,lab[1])
def render_tpl(tpl,d):
    lines=list(tpl)
    for k,sl in SLOTS.items():
        lab=d.get(k,['','',''])
        for (pos,t) in zip(sl,lab):
            if pos: lines[pos[0]]=put_text(lines[pos[0]],pos[1],t)
    knob(lines,d.get((0,14),['','','']))
    return '\n'.join(l.rstrip() for l in lines)
md=sys.argv[1]; s=open(md,encoding='utf-8').read()
blocks=list(re.finditer(r'```text\n(.*?)\n```',s,flags=re.S))
tpl=blocks[0].group(1).split('\n')       # Base, hand-drawn: kept as is
order=[None,1,2,3,4,5,7]                 # doc order: Base, Sym, Num, Nav, Box, Gaming, Fn
out=s[:blocks[0].end()]; last=blocks[0].end()
for m,li in zip(blocks[1:],order[1:]):
    out+=s[last:m.start()]+'```text\n'+render_tpl(tpl,layers[li])+'\n```'; last=m.end()
out+=s[last:]
open(md,'w',encoding='utf-8',newline='\n').write(out)
