"""Real Weasel engine tests. Never attach to the desktop IME or read private databases."""
from pathlib import Path
import os,sys,subprocess,tempfile,shutil
import api as p
here=Path(__file__).resolve()
project=here.parents[1]
if len(sys.argv)<=2:
    src=Path(sys.argv[1]).resolve() if len(sys.argv)==2 else project/"scheme"
    with tempfile.TemporaryDirectory(prefix="rime-test-",dir=project) as folder:
        u=Path(folder)
        shutil.copytree(src,u,dirs_exist_ok=True)
        examples=src.parent/"examples"
        shutil.copyfile(examples/"default.custom.yaml.example",u/"default.custom.yaml")
        for stage in ("build","restart","disabled"):
            if stage=="disabled":
                shutil.copyfile(examples/"zhyrime.custom.yaml.example",u/"zhyrime.custom.yaml")
                (u/"custom_phrase.txt").write_text("Sample Text\tzzdemo\t1\n",encoding="utf8")
            subprocess.run([sys.executable,"-B","-X","utf8",str(here),stage,folder],check=True)
    sys.exit()
mode=sys.argv[1]
u=Path(sys.argv[2]).resolve()
assert u.parent==project and u.name.startswith("rime-test-")
os.chdir(p.root)
c=p.c
d=p.d=c.CDLL(str(p.root/"rime.dll"))
t=p.Traits(c.sizeof(p.Traits)-4,bytes(p.root/"data"),bytes(u),b"Weasel",b"Weasel",b"0.18.0",b"rime.test",None,2,bytes(u))
d.RimeSetup(c.byref(t))
d.RimeInitialize(c.byref(t))
d.RimeCreateSession.restype=p.V
if mode!="restart":
    d.RimeStartMaintenance(1)
    d.RimeJoinMaintenanceThread()
    for sid in p.ids:
        compiled=(u/"build"/(sid+".schema.yaml")).read_text(encoding="utf8")
        assert "zhyrime_input" in compiled, sid
        assert "0.1.0-beta.2" in compiled and "zhyrime_en" in compiled
        assert sid in (u/"build/default.yaml").read_text(encoding="utf8")

def play(seq):
    d.RimeClearComposition(s)
    for opt in (b"ascii_mode",b"zhyrime_english",b"ascii_punct",b"full_shape"):
        d.RimeSetOption(s,opt,0)
    p.read_session()
    out=""
    held=0
    for ch in seq:
        key={"↑":0xffe1,"↓":0xffe1,"⇧":0xffe2,"⇩":0xffe2,"⇥":0xff09,"↵":0xff0d,"⌫":0xff08,"⎋":0xff1b,"◇":32,"②":0xffb2,"▼":0xff54}.get(ch,ord(ch))
        mods=(1<<30) if ch in "↓⇩" else (5 if ch=="◇" else (1 if ch in "↑⇧" else held))
        ok=d.RimeProcessKey(s,key,mods)
        cm,pre,preview,index,menu=p.read_session()
        out+=cm+("" if ok or ch in "↑↓⇧⇩" else ch)
        if ch not in "↑↓⇧⇩":
            d.RimeProcessKey(s,key,mods|(1<<30))
            cm,pre,preview,index,menu=p.read_session()
            out+=cm
        if ch in "↑⇧": held=1
        if ch in "↓⇩": held=0
    state="ASCII" if d.RimeGetOption(s,b"ascii_mode") else "EN" if d.RimeGetOption(s,b"zhyrime_english") else "ZH"
    return out,pre,menu,state


def menu(seq):return play(seq)[2]
def expect(seq,out):
    r=play(seq)
    assert r[:3]==(out,"",[]),(seq,out,r)
def session(sid):
    global s
    p.s=s=p.V(d.RimeCreateSession())
    assert d.RimeSelectSchema(s,sid.encode())
def check(sid):
    assert play("↑↓know")[2][1]=="known"
    word="软件" if sid==p.ids[0] else "軟體"
    alt="軟體" if word=="软件" else "软件"
    print(sid)
    en="↑↓"
    for seq in ["↑↓know","↑↓know2","↑K↓now2","↑W↓indows","↑↓comput","↑↓teh","↑↓recieve","↑↓comptuer","↑↓computr","↑↓researhc","↑↓acommodate"]:
        print(seq,play(seq))
    for seq,out in [
        ("3. ","3."),
        ("3..","3。"),
        ("3.⇥","3。"),
        ("3.14.⇥","3.14。"),
        ("3.②","3.2"),
        ("3.⌫","3"),
        ("1.2.3","1.2.3"),
        ("3:14","3:14"),
        ("nihao.","你好。"),
        ("3.ni ","3.你"),
        ("↑↓know2","known"),
        ("↑↓know1","know"),
        ("↑K↓now2","Known"),
        ("↑↓know②↵","know2"),
        ("↑↓know0↵","know0"),
        ("↑↓know9",menu(en+"know")[8]),
        ("↑↓qzxabc9↵","qzxabc9"),
        ("↑↓comput⇥","computer"),
        ("⇧⇩comput⇥","computer"),
        ("↑↓comput ","comput "),
        ("↑↓comput↵","comput"),
        ("↑↓hello world!","hello world!"),
        ("↑↓comput②⌫⇥","computer"),
        ("↑W↓indows2","Windows11"),
        ("↑↓windows2","Windows11"),
        ("↑IL↓-6 ","IL-6"),
        ("↑COMPUT↓⇥","COMPUTER"),
        ("⇧E⇩ngl⇥ruanjian ","English"+word),
        ("↑↓comput⇥↑↓ruanjian ","computer"+word),
        ("ruanjian ",word),
        ("◇ruanjian ◇ruanjian ",alt+word),
        (chr(92)+"⇥",chr(92)),
        ("↑↓teh2","the"),
        ("↑↓recieve2","receive"),
        ("↑↓teh ","teh "),
        ("↑↓comptuer2","computer"),
        ("↑↓computr2","computer"),
        ("↑↓researhc2","research"),
        ("↑↓acommodate2","accommodate"),
        ("↑C↓omptuer2","Computer"),
        ("↑COMPTUER↓2","COMPUTER"),
    ]:
        expect(seq,out)
    for seq,head in [("3.",[".","。"]),("/3",["三"]),("/fh",["©"]),(chr(96)+"hs",["十"])]:
        assert menu(seq)[:len(head)]==head,(seq,menu(seq))
    for num in "0123456789":expect("3."+num,"3."+num)
    assert "女" in menu("nu") and "女" in menu("nv")
    second=menu(en+"comput=")[1]
    expect(en+"comput=2",second)
    print("page 2",second)
    assert play("↑↓comput⇥")[3]=="EN" and play("↑E↓ngl⇥")[3]=="ZH"
    print("PASS",sid)
def learn():
    en="↑↓"
    assert "vexlumora" not in menu(en+"vexlumo")
    for i in range(3):
        expect(en+"vexlumora ","vexlumora ")
        print("new word",i+1,menu(en+"vexlumo"))
        assert ("vexlumora" in menu(en+"vexlumo"))==(i==2)
    for i in range(4):expect(en+"comptuer ","comptuer ")
    assert "comptuer" not in menu(en+"comptu")
    for i in range(3):expect("↑Z↓orvanta ","Zorvanta")
    for i in range(3):expect("↑↓Vexpro②↵","Vexpro2")
    assert menu(en+"resear")[1]=="research"
    for i in range(5):
        before=menu(en+"resear")
        expect(en+"resear"+str(before.index("researchers")+1),"researchers")
    print("rank",menu(en+"resear"))
    assert menu(en+"resear")[1]=="researchers"
def retained():
    assert "Vexpro2" in menu("↑↓Vexpro")
    for seq,target in [("↑↓vexlumo","vexlumora"),("↑Z↓orvan","Zorvanta"),("↑↓resear","researchers")]:
        print("persist",seq,menu(seq))
        assert menu(seq)[1]==target,(seq,menu(seq))
try:
    for sid in p.ids:
        session(sid)
        if mode=="disabled":
            assert "vexlumora" not in menu("↑↓vexlumo")
            assert "Sample Text" in menu("↑↓zzdemo")
            print("PASS custom",sid)
        elif mode=="restart":retained()
        else:check(sid)
        d.RimeDestroySession(s)
    if mode=="build":
        session(p.ids[0]);learn();d.RimeDestroySession(s)
        session(p.ids[1]);retained();d.RimeDestroySession(s)
finally:
    d.RimeFinalize()
    for f in u.glob("*ERROR*"):print(f.read_text(encoding="utf8",errors="replace")[:1200])
    print("Completed",mode)
