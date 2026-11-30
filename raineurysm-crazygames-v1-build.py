#!/usr/bin/env python3
# Raineurysm CrazyGames build.
# Reads the newest raineurysm-vN.html in this folder and writes
# raineurysm-crazygames-v1.html and raineurysm-crazygames-v1.zip for CrazyGames.
# Run: python3 raineurysm-crazygames-v1-build.py
import os, re, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_HTML = os.path.join(HERE, 'raineurysm-crazygames-v1.html')
OUT_ZIP = os.path.join(HERE, 'raineurysm-crazygames-v1.zip')
versions = [f for f in os.listdir(HERE) if re.fullmatch(r'raineurysm-v\d+\.html', f)]
src = max(versions, key=lambda f: int(re.search(r'\d+', f).group()))
html = open(os.path.join(HERE, src), encoding='utf-8').read()


def swap(old, new):
    global html
    if old not in html:
        sys.exit('build stopped, could not find: ' + old[:80])
    html = html.replace(old, new)


def cut(start, end):
    global html
    a = html.find(start)
    b = html.find(end, a)
    if a < 0 or b < 0:
        sys.exit('build stopped, could not find: ' + start[:60])
    html = html[:a] + html[b + len(end):]


# the shared score board script comes out, a portal build keeps scores on the phone
swap('<script src="https://2026-10-30-orange-scores.vercel.app/sdk.js"></script>\n', '')

# the creator seal carries donate and outside links, CrazyGames does not allow those
cut('  <!-- =====================================================================\n       MOHAVE TECHNOLOGY GROUP // CREATOR SEAL',
    'END CREATOR SEAL ===================== -->')

# no update check, the portal serves the build
swap("    if (!window.fetch || location.protocol.indexOf('http') !== 0) return;", '    return;')
swap('<button id="newver">New version ready, tap to load it</button>', '<button id="newver" style="display:none"></button>')

# the band room joins an outside server, it stays hidden in the portal build
swap('<details>\n    <summary>Band room</summary>', '<details style="display:none">\n    <summary>Band room</summary>')
swap('<button class="btn" id="sceneSend">', '<button class="btn" id="sceneSend" style="display:none">')
swap("  if (sync.room){ roomInput.value = sync.room; sync.connect(); }\n", '')

# the shared high score board stays out
swap('<button class="btn" id="winSubmit">', '<button class="btn" id="winSubmit" style="display:none">')
swap('<button class="btn solid" id="runSubmit">', '<button class="btn solid" id="runSubmit" style="display:none">')
swap('<button class="btn" id="runBoard">', '<button class="btn" id="runBoard" style="display:none">')
html = re.sub(r' Submit run score sends your total to the shared high score board under a three letter tag and starts a fresh run\.', '', html, count=1)
html = re.sub(r'\n      Band room: [^\n]*\n      <br><br>', '', html, count=1)
html = html.replace(', saved scenes you can send to the band room,', ', saved scenes,')
html = html.replace('chase the high score', 'chase your best score')
swap('Lane tempo (in a room this sets the band tempo)', 'Lane tempo')

# no text selection, magnifier or long press menu on phones
swap('</head>', '<style>body{-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;}</style>\n</head>')

# CrazyGames SDK, loaded in the head and started once the page is up
swap('</head>', '<script src="https://sdk.crazygames.com/crazygames-sdk-v3.js"></script>\n</head>')

sdk_boot = r'''<script>
(function(){
  var sdk=null, playing=false;
  function play(on){
    if(!sdk||on===playing) return;
    playing=on;
    try{ if(on) sdk.game.gameplayStart(); else sdk.game.gameplayStop(); }catch(e){}
  }
  ['pickSimple','pickMachine','pickPuzzle'].forEach(function(id){
    var b=document.getElementById(id); if(b) b.addEventListener('click',function(){ play(true); });
  });
  document.addEventListener('visibilitychange',function(){ play(document.visibilityState==='visible'&&!document.getElementById('start').offsetParent); });
  async function boot(){
    if(!window.CrazyGames||!window.CrazyGames.SDK) return;
    try{
      await window.CrazyGames.SDK.init();
      sdk=window.CrazyGames.SDK;
      try{ sdk.game.loadingStop(); }catch(e){}
    }catch(e){ sdk=null; }
  }
  if(document.readyState==='complete') boot(); else window.addEventListener('load',boot);
})();
</script>
</body>'''
idx = html.rfind('</body>')
html = html[:idx] + sdk_boot + html[idx + len('</body>'):]

for bad in ['stripe.com', 'linkedin.com', 'github.com', 'pajamastan.vercel.app', 'orange-scores.vercel.app', 'Band room:', 'shared high score']:
    if bad in html:
        sys.exit('build stopped, still has ' + bad)

open(OUT_HTML, 'w', encoding='utf-8').write(html)
with zipfile.ZipFile(OUT_ZIP, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('index.html', html)
print('built', OUT_ZIP, 'from', src, len(html), 'bytes')
