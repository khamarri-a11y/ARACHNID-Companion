"""Boot the actual remapped mod on a disposable Fabric dedicated server.
Only test infrastructure; not shipped in the mod. No public network listener.
"""
import subprocess, pathlib, time, shutil, urllib.request, os, signal, json, sys
root=pathlib.Path.cwd()
folder=root/'smoke250';folder.mkdir(exist_ok=True)
mods=folder/'mods';mods.mkdir(exist_ok=True)
jars=[p for p in (root/'build/libs').glob('*.jar') if not p.name.endswith(('-sources.jar','-dev.jar'))]
assert len(jars)==1,jars
shutil.copyfile(jars[0],mods/jars[0].name)
def fetch(url,p):
    request=urllib.request.Request(url,headers={'User-Agent':'ARACHNID-CI/2.5'})
    with urllib.request.urlopen(request,timeout=45) as response,p.open('wb') as f: shutil.copyfileobj(response,f)
fetch('https://meta.fabricmc.net/v2/versions/loader/1.20.1/0.15.11/1.0.3/server/jar',folder/'fabric-server.jar')
# Fabric API is already resolved by Loom from Maven. Reuse original aggregate JAR, not a remapped development JAR.
candidates=list((pathlib.Path.home()/'.gradle/caches/modules-2/files-2.1/net.fabricmc.fabric-api/fabric-api/0.92.2+1.20.1').rglob('*.jar'))
candidates=[p for p in candidates if not p.name.endswith(('-sources.jar','-javadoc.jar'))]
assert candidates,'Fabric API aggregate not cached'
shutil.copyfile(candidates[0],mods/'fabric-api.jar')
(folder/'eula.txt').write_text('eula=true\n')
(folder/'server.properties').write_text('server-ip=127.0.0.1\nserver-port=25586\nonline-mode=false\nlevel-type=minecraft:flat\ngenerate-structures=false\nview-distance=3\nsimulation-distance=3\nspawn-protection=0\nmotd=Isolated CI smoke test\n')
log=folder/'smoke.log'
result={'boot':False,'entities':False,'stopped':False}
with log.open('w') as f:
    proc=subprocess.Popen(['java','-Darachnid.test259=true','-Darachnid.test263=true','-Darachnid.test265=true','-Darachnid.test266=true','-Darachnid.test267=true','-Darachnid.test269=true','-Xms512M','-Xmx2G','-jar','fabric-server.jar','nogui'],cwd=folder,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT,text=True,start_new_session=True)
    def waitfor(predicate,seconds):
        deadline=time.monotonic()+seconds
        while time.monotonic()<deadline:
            text=log.read_text(errors='replace')
            if predicate(text): return text
            if proc.poll() is not None: raise RuntimeError('Server exited unexpectedly: '+text[-4000:])
            time.sleep(1)
        raise TimeoutError(log.read_text(errors='replace')[-4000:])
    def command(s): proc.stdin.write(s+'\n');proc.stdin.flush()
    try:
        waitfor(lambda t:'Done (' in t and 'For help, type' in t,210);result['boot']=True
        waitfor(lambda t:'ARACHNID_V259_RUNTIME_PASS' in t,30);result['runtime259']=True
        waitfor(lambda t:'ARACHNID_V263_RUNTIME_PASS' in t,30);result['runtime263']=True
        waitfor(lambda t:'ARACHNID_V265_RUNTIME_PASS' in t,30);result['runtime265']=True
        waitfor(lambda t:'ARACHNID_V266_RUNTIME_PASS' in t,30);result['runtime266']=True
        waitfor(lambda t:'ARACHNID_V267_RUNTIME_PASS' in t,30);result['runtime267']=True
        waitfor(lambda t:'ARACHNID_V269_RUNTIME_PASS' in t,30);result['runtime269']=True
        # Validate entity registrations and constructor/data tracker creation in a real loaded world.
        command('execute in minecraft:overworld positioned 0 4 0 run summon arachnid_pilot:walker ~ ~ ~')
        command('execute in minecraft:overworld positioned 0 4 0 run summon arachnid_pilot:leg_contact ~ ~ ~')
        command('execute in minecraft:overworld positioned 0 4 0 run summon arachnid_pilot:orbital_pod ~ ~ ~')
        command('say ARACHNID_SMOKE_ENTITIES')
        t=waitfor(lambda t:'ARACHNID_SMOKE_ENTITIES' in t,30)
        # The summoned ownerless walker/pod are intentionally discarded by the registry guards.
        assert t.count('Summoned new')>=3 and 'Unable to summon' not in t,t[-4000:]
        result['entities']=True
        command('stop');proc.wait(timeout=60);result['stopped']=proc.returncode==0
        assert result['stopped'],proc.returncode
    finally:
        if proc.poll() is None:
            try: os.killpg(proc.pid,signal.SIGTERM);proc.wait(timeout=15)
            except Exception: os.killpg(proc.pid,signal.SIGKILL)
        (folder/'result.json').write_text(json.dumps(result,indent=2))
        print(log.read_text(errors='replace')[-10000:])
assert all(result.values()),result
print('Dedicated Fabric server startup, three entity constructors and clean shutdown passed.')
