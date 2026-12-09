#!/usr/bin/env python3
"""The checks for the board chrome (assets/board.css and board.js), in headless Chrome.
Run: python3 scripts/test_board.py"""
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

KIT = Path(__file__).with_name('kit.py')
CHROME = os.environ.get('CHROME') or next((p for p in (
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    shutil.which('google-chrome'), shutil.which('chromium'), shutil.which('chromium-browser')) if p and Path(p).exists()), None)
if not CHROME:
    sys.exit('test_board.py: skipped, no Chrome found (set CHROME to its path)')

TWEAK = ('<div class="mk-tweaks"><div class="mk-tweak" data-var="--%s"><span>%s</span><div>'
         '<button data-v="1" %s aria-pressed="true">S</button><button data-v="2">L</button></div></div></div>')
VIEW, SIZE = TWEAK % ('v', 'View', ''), TWEAK % ('t', 'Size', 'data-rec')
FRAME = '<figure class="mk-opt" data-mk="%s"><figcaption><b>%s</b></figcaption>%s<div class="mk-screen"></div>%s</figure>'
BAR = ('<nav class="mk-modes" data-all="All"><button data-mode="grid">Side</button>'
       '<button data-mode="one">Real</button><button data-mode="canvas">Canvas</button></nav>')
PICK = '<button class="mk-pick">Pick</button>'
# a flow with one lane: a step in words (how many words changes its height), an arrow, a step that is drawn
FLOW = ('<section class="mk-flow" data-mk="%s"><header><b>%s</b></header><div class="mk-lanes"><section class="mk-lane">'
        '<p class="mk-label">Who</p><div class="mk-steps"><div class="mk-node">%s</div><div class="mk-arrow">tap</div>'
        '<div class="mk-step"><p class="mk-stepn"><b>1</b>Step</p><div class="mk-screen"></div></div></div></section></div></section>')
SIDE = '<aside class="mk-side"><section><h2>Pieces</h2></section><section><h2>Next</h2></section></aside>'


def board(head, main, after=BAR):
    return ('<!doctype html><html><head><meta charset="utf-8"><title>T</title><style>/*embed:@mockui/board.css*/</style>'
            '<style>.mk-opt,.mk-flow{--v:1;--t:1}</style></head><body><main class="mk-page"><header class="mk-head">'
            '<div><h1>T</h1></div>' + head + '<p class="mk-lead">Lead</p></header><section class="mk-main">' + main
            + '</section>' + SIDE + '</main>' + after + '<script>/*embed:@mockui/board.js*/</script></body></html>')


BOARDS = {
    # one option: frames beside the decision card, a shared view in the header
    'card': board(VIEW, '<div class="mk-grid">' + FRAME % ('Today', 'Today', '', '') + FRAME % ('A', 'A', '', '') + '</div>'
                  '<div class="mk-panel"><p class="mk-hint">Hint</p><section class="mk-about" data-mk="Today"><p>t</p></section>'
                  '<section class="mk-about" data-mk="A">' + SIZE + PICK + '</section></div>'),
    # two options: the card shows one part at a time and opens on the recommended one
    'tabs': board(VIEW, '<div class="mk-grid">' + ''.join(FRAME % (n, n, '', '') for n in ('Today', 'A', 'B')) + '</div>'
                  '<div class="mk-panel"><p class="mk-why">why</p><p class="mk-hint">Hint</p><section class="mk-about" data-mk="Today"><p>t</p></section>'
                  '<section class="mk-about" data-mk="A">' + SIZE + PICK + '</section>'
                  '<section class="mk-about mk-best" data-mk="B">' + SIZE + PICK + '</section></div>'),
    # a board from before the tabs: each option a column with its own text
    'columns': board(VIEW, '<div class="mk-grid">' + FRAME % ('Today', 'Today', '', '')
                     + FRAME % ('A', 'A', SIZE, PICK) + FRAME % ('B', 'B', SIZE, PICK) + '</div>'),
    # a board from before the bar: its two buttons become the bar
    'old': board('', '<button class="mk-flip" data-on="Side">Real · ← →</button><div class="mk-grid">'
                 + FRAME % ('Today', 'Today', '', '') + FRAME % ('A', 'A', SIZE, PICK) + '</div>',
                 '<button class="mk-cbtn" data-all="All">Canvas</button>'),
    # a flow board: today and two flows side by side, a column each; each step's changes under it, the card holds
    # only the decision, and Today's tab takes its flow's tag
    'flows': board(VIEW, '<div class="mk-flows">' + (FLOW % ('Today', 'Today', 'short')).replace('<header>', '<header><span class="mk-tag">Hoy</span>')
                   + (FLOW % ('A', 'A', 'many more words, ' * 8)).replace('<div class="mk-screen"></div>', '<div class="mk-screen"></div><ul class="mk-changes"><li>one</li><li>two</li></ul>')
                   .replace('</div></section></div></section>', '</div><p class="mk-branch"><b>If:</b> then.</p></section></div></section>')
                   + FLOW % ('B', 'B', 'short') + '</div><div class="mk-panel"><p class="mk-why">why</p><p class="mk-hint">Hint</p>'
                   '<section class="mk-about" data-mk="Today"><p>t</p></section><section class="mk-about" data-mk="A">' + SIZE + PICK
                   + '</section><section class="mk-about mk-best" data-mk="B">' + SIZE + PICK + '</section></div>'),
    # one flow, a plan: it lies down beside its card
    'path': board(VIEW, '<div class="mk-flows">' + FLOW % ('Plan', 'Plan', 'short') + '</div>'
                  '<div class="mk-panel"><section class="mk-about" data-mk="Plan">' + SIZE + PICK + '</section></div>'),
    # one flow lying down with many steps: far wider than tall
    'wide': board(VIEW, '<div class="mk-flows">' + (FLOW % ('Plan', 'Plan', 'short')).replace(
                      '<div class="mk-step">', '<div class="mk-step"><p class="mk-stepn"><b>1</b>Step</p><div class="mk-screen"></div></div><div class="mk-arrow">tap</div>' * 7 + '<div class="mk-step">')
                  + '</div><div class="mk-panel"><section class="mk-about" data-mk="Plan">' + SIZE + PICK + '</section></div>'),
    # frames as wide as a laptop window: one per row, so the card's tabs bring a frame into view
    'stacked': board(VIEW + '<style>:root{--mk-w:1280px;--mk-h:800px;--mk-zmin:.5}</style>',
                     '<div class="mk-grid">' + ''.join(FRAME % (n, n, '', '') for n in ('Today', 'A', 'B')) + '</div>'
                     '<div class="mk-panel"><section class="mk-about" data-mk="Today"><p>t</p></section>'
                     '<section class="mk-about" data-mk="A">' + PICK + '</section><section class="mk-about mk-best" data-mk="B">' + PICK + '</section></div>'),
    # a later round: one option now, and the round before it, kept in the card
    'rounds': board(VIEW, '<div class="mk-grid">' + ''.join(FRAME % (n, n, '', '') for n in ('Today', 'A3', 'A2', 'B2')) + '</div>'
                    '<div class="mk-panel"><section class="mk-about" data-mk="Today"><p>t</p></section>'
                    '<section class="mk-about" data-mk="A3">' + SIZE + PICK + '</section>'
                    '<section class="mk-round" data-round="Round 2"><p class="mk-said">said</p><section class="mk-about" data-mk="A2">'
                    + SIZE + PICK + '</section><section class="mk-about" data-mk="B2">' + PICK + '</section></section></div>'),
    # an audit's plan: steps in order, no Today and no tabs, one pick for the whole plan; tall enough to scroll in the canvas
    'plan': board(VIEW, '<div class="mk-grid">' + ''.join(FRAME % (n, n, '', '') for n in ('1', '2', '3')) + '</div>'
                  '<div class="mk-panel"><p class="mk-why">why</p><p class="mk-hint">Hint</p>'
                  + ''.join('<section class="mk-about" data-mk="%s" style="height:500px"><header><span class="mk-tag">%s</span><b>Step</b></header>%s</section>'
                            % (n, n, t) for n, t in (('1', SIZE), ('2', SIZE), ('3', '')))
                  + '<button class="mk-pick" data-mk="Plan">Copy plan</button></div>'),
    # a flow board from before the card: each flow a block with its own text
    'flow': board(VIEW, '<section class="mk-flow" data-mk="A">' + SIZE + PICK + '</section>'),
    'live': board('', '<nav class="mk-switch"><button data-show="a" aria-current="true">A</button><button data-show="b">B</button></nav>'
                  '<div class="mk-stage"><div data-variant="a">a</div><div data-variant="b" hidden>b</div></div>'
                  '<div class="mk-grid">' + FRAME % ('A', 'A', '', '') + '</div>'),
}

PROBE = r'''
var q=function(s){return document.querySelector(s)}, qa=function(s){return [].slice.call(document.querySelectorAll(s))}, R={};
var z=function(){return getComputedStyle(document.documentElement).getPropertyValue('--mk-z').trim()};
var key=function(k){document.dispatchEvent(new KeyboardEvent('keydown',{key:k}))};
var box=function(e){var r=e.getBoundingClientRect(); return [Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)]};
var set=function(o,n){return o.style.getPropertyValue(n)}, opts=qa('.mk-opt,.mk-flow'), copied=[];
Object.defineProperty(navigator,'clipboard',{value:{writeText:function(s){copied.push(s);return Promise.resolve()}}});
R.modes=qa('.mk-modes [data-mode]').map(function(b){return b.dataset.mode}); R.left=qa('.mk-flip,.mk-cbtn').length;
R.pressed=qa('.mk-modes [aria-pressed=true]').map(function(b){return b.dataset.mode});
R.stack=q('.mk-page').classList.contains('mk-stack'); R.height=innerHeight;
if(q('.mk-panel')){ R.frame=box(opts[1]||opts[0]); R.card=box(q('.mk-panel')); R.grid=box(q('.mk-grid,.mk-flows')); R.next=box(qa('.mk-side section')[1]); }
var fl=qa('.mk-flows>.mk-flow'), tops=function(){return fl.map(function(f){return Math.round(f.querySelector('.mk-step').getBoundingClientRect().top)})};
if(fl.length){ R.cols=q('.mk-flows').classList.contains('mk-cols'); R.lefts=fl.map(function(f){return box(f)[0]}); R.steps=tops(); }
var tabs=qa('.mk-tabs button'), mk=function(e){return e.dataset.mk};
var seen=function(){return [qa('.mk-opt[data-cur],.mk-flow[data-cur]').map(mk).join(),qa('.mk-about').filter(function(p){return p.offsetParent}).map(mk).join(),
  qa('.mk-tabs [aria-pressed=true]').map(function(b){return b.textContent}).join()]};
var hint=function(){var h=q('.mk-hint'); return h?h.previousElementSibling.className:''}, dim=function(){return fl.map(function(f){return getComputedStyle(f).opacity}).join()};
R.hint=[hint()];
if(tabs.length){ R.tabs=tabs.map(function(b){return b.textContent+(b.className?'*':'')}); R.open=seen(); R.dim=[dim()];
  opts[2].dispatchEvent(new MouseEvent('mouseenter')); R.hot=[tabs[2].className,opts[2].classList.contains('mk-hot')];
  opts[2].dispatchEvent(new MouseEvent('mouseleave')); R.hot.push(tabs[2].className);
  opts[1].querySelector('.mk-screen').click(); R.hint.push(hint(),localStorage.getItem('mockui-hint')); R.dim.push(dim()); R.framed=seen(); tabs[0].click(); R.tabbed=seen();
  var y0=scrollY; tabs[1].click(); R.reveal=[y0,Math.round(scrollY),box(opts[1])[1]]; scrollTo(0,0); }
var chips=qa('.mk-rounds button'), shown=function(){return qa('.mk-opt').filter(function(o){return o.offsetParent}).map(mk).join()};
if(chips.length){ R.rowlast=q('.mk-panel').lastElementChild.className; R.round=[qa('.mk-rounds b').map(function(b){return b.textContent}).join(),chips.map(function(b){return b.textContent}).join(),shown(),seen()[1]];
  chips[1].click(); R.called=[shown(),seen()[1],!!q('.mk-said').offsetParent,chips[1].getAttribute('aria-pressed')];
  q('.mk-about[data-cur] .mk-pick').click(); R.oldpick=copied.splice(0);
  chips[1].click(); R.back=[shown(),seen()[1]]; chips[0].click(); opts[1].querySelector('.mk-screen').click(); R.frameback=shown(); }
var view=q('.mk-head .mk-tweak button:last-child'); if(view){ view.click(); R.view=opts.map(function(o){return set(o,'--v')}); }
var size=qa('.mk-tweak [data-rec]')[0]; if(size){ size.nextSibling.click(); R.size=opts.map(function(o){return set(o,'--t')}); }
if(q('.mk-pick')){ q('.mk-pick').click(); R.copied=copied; }
var canvas=q('.mk-modes [data-mode=canvas]');
if(canvas){ canvas.click();
  var pc=q('.mk-panel'), out=function(){return q('.mk-modes output').textContent};
  if(pc){ var fr=qa('.mk-world .mk-screen').filter(function(e){return e.offsetParent}).map(box), cr=box(pc), mid=cr[2]+24+(innerWidth-cr[2]-24)/2;
    R.dock=[pc.parentNode===document.body,getComputedStyle(pc).position,cr[2]-cr[0],Math.min.apply(0,fr.map(function(b){return b[0]}))>=cr[2]+24,
      Math.max.apply(0,fr.map(function(b){return b[2]}))<=innerWidth,out()];
    var click=function(e){ var b=box(e), at={clientX:(b[0]+b[2])/2,clientY:(b[1]+b[3])/2,bubbles:true,pointerId:1};
      q('.mk-board').dispatchEvent(new PointerEvent('pointerdown',at)); q('.mk-board').dispatchEvent(new PointerEvent('pointerup',at)); };
    /* a plan: every step shows, and a click on the second frame brings its step to the top of the card */
    if(q('.mk-panel>.mk-pick')){ var steps=qa('.mk-panel .mk-about'), two=steps[1]; click(opts[1].querySelector('.mk-screen'));
      R.step=[steps.filter(function(p){return p.offsetParent}).length,pc.scrollTop>0,Math.round(two.getBoundingClientRect().top-pc.getBoundingClientRect().top)]; }
    /* a click on the first frame (a press and a release in one place) */
    var sc=opts[0].querySelector('.mk-screen'), b=box(sc), at={clientX:(b[0]+b[2])/2,clientY:(b[1]+b[3])/2,bubbles:true,pointerId:1};
    q('.mk-board').dispatchEvent(new PointerEvent('pointerdown',at)); q('.mk-board').dispatchEvent(new PointerEvent('pointerup',at));
    b=box(sc); R.near=[seen()[0],seen()[2],out(),Math.abs((b[0]+b[2])/2-mid)<=2,b[1]>=0&&b[3]<=innerHeight-84]; }
  key('1'); R.canvas=[document.body.classList.contains('mk-con'),q('.mk-modes output').textContent,q('.mk-screen')?q('.mk-screen').offsetWidth:0];
  if(fl.length) R.level=tops();
  canvas.click(); R.closed=[document.body.classList.contains('mk-con'),q('.mk-page').style.transform];
  if(pc) R.undock=[pc.parentNode.classList.contains('mk-main'),pc.classList.contains('mk-dock'),getComputedStyle(pc).position]; }
var sw=qa('.mk-switch button'); if(sw.length){ sw[1].click(); R.shown=qa('.mk-stage [data-variant]').map(function(v){return v.hidden}); }
R.wide=document.documentElement.scrollWidth>innerWidth; return R;'''


def probe(page):
    """Runs PROBE in the page once it has loaded and returns what it found, and any script error."""
    page.write_text(page.read_text(encoding='utf-8').replace('</body>', (
        '<script>addEventListener("error",function(e){document.documentElement.setAttribute("data-err",e.message)});'
        'addEventListener("load",function(){document.body.setAttribute("data-probe",JSON.stringify((function(){%s})()))});'
        '</script></body>') % PROBE), encoding='utf-8')
    dom = subprocess.run([CHROME, '--headless=new', '--user-data-dir=' + str(page.with_suffix('.profile')), '--disable-gpu', '--window-size=1280,887', '--virtual-time-budget=3000', '--force-prefers-reduced-motion',
                          '--dump-dom', page.as_uri()], capture_output=True, text=True).stdout
    found, error = re.search(r'data-probe="([^"]*)"', dom), re.search(r'data-err="([^"]*)"', dom)
    assert found and not error, 'the board script failed: ' + (html.unescape(error.group(1)) if error else 'no result')
    return json.loads(html.unescape(found.group(1)))


with tempfile.TemporaryDirectory() as tmp:
    R = {}
    for name, source in BOARDS.items():
        (Path(tmp) / 'src.html').write_text(source, encoding='utf-8')
        done = subprocess.run([sys.executable, str(KIT), '--root', tmp, 'inline', tmp + '/src.html', tmp + '/' + name + '.html'],
                              capture_output=True, text=True)
        assert done.returncode == 0, done.stderr
        R[name] = probe(Path(tmp) / (name + '.html'))
        assert not R[name]['wide'], name + ': the page scrolls sideways'

card, tabs, cols, old, flows, path, flow, live, rounds = (R[k] for k in ('card', 'tabs', 'columns', 'old', 'flows', 'path', 'flow', 'live', 'rounds'))
assert not card['stack'] and card['card'][2] <= card['grid'][0], 'the card sits to the left of the frames'
assert card['frame'][3] <= card['height'] - 64, 'beside the card, frames end above the bar on the first screen'
assert card['next'][0] == card['card'][0], 'what comes next lines up under the card'
assert card['view'] == ['2', '2'] and card['size'] == ['', '2'], 'a view sets every frame; a tweak in the card, its own frame'
assert card['copied'] == ['T: A. Size L'], 'the pick carries the option and its tweaks, not the views'
assert card['canvas'] == [True, '100 %', 402] and card['closed'] == [False, '']
assert card['dock'][:5] == [True, 'fixed', 384, True, True], 'in the canvas the card stays at the left, at its size, with every frame beside it'
assert card['undock'] == [True, False, 'sticky'], 'back on the page, the card returns to its place'
assert card['near'][2] != card['dock'][5] and card['near'][3:] == [True, True], 'a click on a frame brings its screen close, centred beside the card'
assert tabs['dock'][:5] == [True, 'fixed', 384, True, True] and tabs['near'][:2] == ['Today', 'Today'], 'a click on a frame in the canvas chooses it'
assert flows['dock'][:5] == [True, 'fixed', 384, True, True] and flows['near'][0] == 'Today' and flows['near'][3:] == [True, True], 'so does a click on a flow'
assert int(R['wide']['dock'][5].split()[0]) >= 40, 'a board far wider than tall opens at the height of the window'
assert 'tabs' not in card, 'one option needs no tabs'
assert card['hint'] == [''], 'with one option the line under the tabs goes'
assert tabs['hint'] == ['mk-tabs', '', '1'] and flows['hint'] == ['mk-tabs', '', '1'], 'the line sits under the tabs until the first touch, which is remembered'
assert tabs['hot'] == ['mk-best mk-hot', True, 'mk-best'], 'a frame and its tab light up together under the cursor'
assert flows['dim'] == ['1,1,1', '0.4,1,0.4'] and tabs['dim'] == ['', ''], 'from the first touch the other flows dim'
st = R['stacked']
assert st['stack'] is False and st['reveal'][0] == 0 and st['reveal'][1] > 0 and st['reveal'][2] == 24, 'a tab brings a frame below the fold into view'
assert tabs['reveal'][:2] == [0, 0] and flows['reveal'][:2] == [0, 0], 'a tab whose frame is in view leaves the page where it is'
assert tabs['tabs'] == ['Today', 'A', 'B*'] and tabs['open'] == ['B', 'B', 'B'], 'the card opens on the recommended option'
assert tabs['framed'] == ['A', 'A', 'A'] and tabs['tabbed'] == ['Today', 'Today', 'Today'], 'a frame or a tab chooses the part'
assert not tabs['stack'] and tabs['frame'][3] <= tabs['height'] - 64, 'three frames fit beside the card on the first screen'
assert tabs['size'] == ['', '2', ''] and tabs['copied'] == ['T: A. Size L'], 'a tweak in a part sets its own frame'
assert cols['modes'] == ['grid', 'canvas'] and cols['pressed'] == ['grid'] and cols['view'] == ['2', '2', '2']
assert cols['size'] == ['', '2', ''] and cols['copied'] == ['T: A. Size L'], 'a tweak in a column sets that column only'
assert old['modes'] == ['grid', 'canvas'] and old['left'] == 0, 'an older board gets the bar, without its real-size mode'
assert flows['cols'] and flows['lefts'] == sorted(set(flows['lefts'])), 'today and two flows stand side by side, a column each'
assert len(set(flows['steps'])) == 1 and len(set(flows['level'])) == 1, 'the same step sits at one height in every flow, in the canvas too'
assert not flows['stack'] and flows['card'][2] <= flows['grid'][0], 'the card sits to the left of the flows'
assert flows['tabs'] == ['Hoy', 'A', 'B*'] and flows['open'] == ['B', 'B', 'B'], 'the card opens on the recommended flow'
assert flows['framed'] == ['A', 'A', 'A'] and flows['tabbed'] == ['Today', 'Today', 'Hoy'], 'a flow or a tab chooses the part; a part with no tag shows its flow\'s'
assert flows['view'] == ['2', '2', '2'] and flows['size'] == ['', '2', ''] and flows['copied'] == ['T: A. Size L']
assert not path['cols'] and 'tabs' not in path and not path['stack'] and path['card'][2] <= path['grid'][0], 'one flow lies down beside its card'
assert path['size'] == ['2'] and path['copied'] == ['T: Plan. Size L']
assert rounds['round'] == ['Round 2', 'A2,B2', 'Today,A3', 'Today,A3'], 'an earlier round waits in a row of the card, its frames out of sight'
assert rounds['rowlast'] == 'mk-rounds', 'the row of earlier rounds sits at the end of the card, under the pick'
assert rounds['called'] == ['Today,A3,B2', 'B2', True, 'true'], 'an earlier option comes beside the current frames, alone in the card'
assert rounds['oldpick'] == ['T: B2'] and rounds['back'] == ['Today,A3', 'Today,A3'], 'it can be picked, and pressed again it leaves'
assert rounds['frameback'] == 'Today,A3' and 'tabs' not in rounds, 'a current frame takes it away too'
assert rounds['view'] == ['2'] * 4 and rounds['size'] == ['', '2', '', ''] and rounds['copied'] == ['T: A3. Size L']
plan = R['plan']
assert 'tabs' not in plan and plan['hint'] == [''], 'a plan has no tabs and no line under them'
assert plan['size'] == ['2', '', ''] and plan['copied'] == ['T: Plan. 1 Size L; 2 Size S'], 'the plan pick carries every step\'s tweaks, each after its number'
assert plan['dock'][:5] == [True, 'fixed', 384, True, True] and plan['step'] == [3, True, 18], 'in the canvas every step shows, and a click on a frame brings its step to the top of the card'
assert flow['modes'] == ['grid', 'canvas'] and flow['view'] == ['2'] and flow['copied'] == ['T: A. Size L'] and flow['canvas'][0]
assert live['modes'] == [] and live['shown'] == [True, False], 'a live board has no bar and still switches'
print('board chrome: ok')
