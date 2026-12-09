/* mockui chrome behavior. Fixed, like board.css: kit.py puts it into the board when it is built. */
(function(){
  var root=document.documentElement, on=false;
  var all=function(s,e){ return [].slice.call((e||document).querySelectorAll(s)); };
  /* the frames: the options of a compare board, or the flows of a flow board */
  var page=document.querySelector('.mk-page'), grid=document.querySelector('.mk-main>.mk-grid,.mk-page>.mk-grid,.mk-main>.mk-flows'),
      opts=grid?[].slice.call(grid.children):[], card=document.querySelector('.mk-main>.mk-panel');
  /* Earlier rounds (references/rounds.md): a part of the card inside mk-round speaks for an option
     of a round already decided. Its frame waits out of sight, named after its round. */
  var isOld=function(e){ return e.classList.contains('mk-old'); }, rounds=card?all('.mk-round',card):[];
  rounds.forEach(function(r){
    all('.mk-about',r).forEach(function(p){
      opts.forEach(function(o){
        if(o.dataset.mk!==p.dataset.mk) return;
        o.classList.add('mk-old'); var t=o.querySelector('.mk-tag'); if(t){ t.dataset.tag=t.textContent; t.textContent=r.dataset.round+' · '+t.textContent; }
      });
    });
  });
  var flows=!!grid&&grid.classList.contains('mk-flows'), cols=flows&&opts.filter(function(o){ return !isOld(o); }).length>1;
  if(cols) grid.classList.add('mk-cols');   /* two or three flows: a column each. One flow lies down. */

  /* Frames as large as the options fit side by side, up to --mk-zmax of real size, and never
     taller than the window, so a whole screen can be seen at once. Beside a decision card they
     also end above the fold of the first screen, clear of the bar, and the page narrows to the
     frames and the card, so nothing is left empty between them. */
  function pass(){
    if(on||!page) return;   /* the canvas sets its own scale */
    var cs=getComputedStyle(root), num=function(v){ return parseFloat(cs.getPropertyValue(v)); };
    var w=num('--mk-w'), h=num('--mk-h'), max=num('--mk-zmax')||1, min=num('--mk-zmin')||.7, n=0;
    var pad=parseFloat(getComputedStyle(page).paddingLeft)*2, side=num('--mk-side')+32;
    var cap=parseFloat(getComputedStyle(page).getPropertyValue('--mk-max'))||1480;
    var whole=Math.min(cap,root.clientWidth)-pad, wide=root.clientWidth>=1000;
    if(card) min=Math.min(min,.45);   /* a frame under its name alone can be smaller than a column of text */
    /* the card goes beside the frames when one frame fits there; otherwise under them */
    /* flows: the card goes beside them when every column fits there, or one lane when the flow lies down */
    var shown=opts.filter(function(o){ return o.offsetParent; }).length;
    var fw=cols?shown*w*parseFloat(getComputedStyle(grid).getPropertyValue('--mk-z'))+24*(shown-1):560;
    var beside=!!card&&wide&&(flows?whole-side>=fw:(whole-side)/w>=min), width=whole-(beside?side:0);
    page.classList.toggle('mk-stack',card?!beside:!wide);
    if(flows){ page.style.maxWidth=beside&&cols?Math.max(960,Math.ceil(fw)+side)+pad+'px':''; level(); return; }
    all('.mk-grid').forEach(function(g){ if(g.clientWidth) n=Math.max(n,all('.mk-opt',g).filter(function(o){ return o.offsetParent; }).length); });
    if(!n||!w) return;
    n=Math.min(n,4);
    /* A column narrower than --mk-zmin of real size cannot hold its caption and tweaks: wrap to fewer per row instead. */
    while(n>1&&(width-24*(n-1))/(n*w)<min) n--;
    /* 96: the frame's name and the bar. Never under 55 %: a window that short cuts the frames a little. */
    var room=card?Math.max(innerHeight-grid.getBoundingClientRect().top-scrollY-96,.55*h):innerHeight*.94;
    var z=Math.min(max,(width-24*(n-1))/(n*w),room/h);
    if(width<w*1.2) z=Math.min(1,width/w);            /* phone-width window: one per row */
    /* Round down: rounding up makes the columns a hair wider than the row and drops the last one. */
    z=Math.floor(Math.max(.4,z)*1000)/1000;
    root.style.setProperty('--mk-z',z.toFixed(3));
    page.style.maxWidth=beside?Math.max(960,Math.ceil(n*w*z)+24*(n-1)+side)+pad+'px':'';
  }
  /* Twice: a narrower page can wrap the header onto one more line, which moves the frames down. */
  function fit(){ pass(); pass(); stick(); }
  /* Flows in columns: the same step of every flow at the same height. Each header, lane name and step
     is padded to the tallest of its row; then each lane, for a flow that ends sooner.
     ponytail: subgrid would need the number of rows in the CSS, so the script levels them. */
  function level(){
    if(!cols) return;
    var k=page.getBoundingClientRect().width/page.offsetWidth||1;   /* the canvas scales the page */
    var even=function(rows){
      Object.keys(rows).forEach(function(key){
        var es=rows[key], hs=es.map(function(e){ e.style.marginBottom=''; return e.getBoundingClientRect().height/k; }), top=Math.max.apply(0,hs);
        es.forEach(function(e,i){ var cs=getComputedStyle(e); if(top-hs[i]>.5) e.style.marginBottom=parseFloat(cs.marginBottom)+(top-hs[i])/(parseFloat(cs.zoom)||1)+'px'; });
      });
    };
    var steps={}, lanes={}, put=function(o,key,e){ if(e) (o[key]=o[key]||[]).push(e); };
    opts.forEach(function(f){
      put(steps,'h',f.querySelector('header'));
      all('.mk-lane',f).forEach(function(l,i){
        put(lanes,i,l); put(steps,i+'n',l.querySelector('.mk-label'));
        all('.mk-steps>*',l).forEach(function(s,j){ put(steps,i+'.'+j,s); });
      });
    });
    even(steps); even(lanes);
  }
  /* Side by side, the card or the frames stay in view while the other is read. One taller than the
     window sticks by its foot instead, clear of the bar, so all of it can be reached. */
  function stick(){ [card,grid].forEach(function(e){ if(e) e.style.top=Math.min(24,innerHeight-e.offsetHeight-80)+'px'; }); }
  fit(); addEventListener('resize',fit);
  if(document.fonts) document.fonts.ready.then(fit);   /* the product's fonts change the height of a step */
  all('.mk-past').forEach(function(d){ d.addEventListener('toggle',fit); });

  /* The chosen option. With two or more options the card shows one part at a time: the one whose
     frame is chosen with the card's tabs or by clicking a frame.
     It opens on the recommended one (mk-best). */
  var parts=card?all('.mk-about',card):[], tabs=[], chips=[];
  var home=opts.filter(function(o){ return !isOld(o); }).length>1?1:0, cur=home;
  var frameOf=function(p){ for(var i=0;i<opts.length;i++) if(opts[i].dataset.mk===p.dataset.mk) return i; return -1; };
  /* A part's name for its tab or chip: its own tag, else its frame's (a flow's part has no header), else its data-mk. */
  var tagOf=function(p){ var t=p.querySelector('.mk-tag')||(opts[frameOf(p)]||p).querySelector('.mk-tag'); return t?t.dataset.tag||t.textContent:p.dataset.mk; };
  var at=function(i){
    if(!opts.length) return;
    cur=(i+opts.length)%opts.length;
    var then=isOld(opts[cur]); if(!then) home=cur;
    opts.forEach(function(o,j){ o.toggleAttribute('data-cur',j===cur); });
    parts.forEach(function(p,j){
      var on=frameOf(p)===cur; p.toggleAttribute('data-cur',on);
      [tabs[j],chips[j]].forEach(function(b){ if(b) b.setAttribute('aria-pressed',on); });
    });
    if(card) card.classList.toggle('mk-then',then);
    fit();   /* another part, another height; a frame from an earlier round joins or leaves the row */
  };
  /* A tab or a chip brings its frame into view when the frame is mostly out of it (frames in rows
     that wrap, an earlier round's frame at the end); a frame already in view stays still. */
  var reveal=function(){
    var o=opts[cur]; if(on||!o||!o.offsetParent) return;
    var r=o.getBoundingClientRect(), room=innerHeight-80, seen=Math.min(r.bottom,room)-Math.max(r.top,0);
    if(seen>=Math.min(r.height,room)*.6) return;
    scrollTo({top:scrollY+r.top-24,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});
  };
  /* The line under the tabs says what can be touched. It leaves at the first touch of a tab or a frame, and
     a board opened after that goes without it (ponytail: one key per browser, not per board). The first
     touch also dims the other flows of a flow board (board.css). */
  var hint=card&&card.querySelector('.mk-hint'), learnt=function(){ try{ return localStorage.getItem('mockui-hint')==='1'; }catch(e){ return false; } };
  var touch=function(){
    if(grid) grid.dataset.touched='';
    if(hint){ hint.remove(); hint=null; try{ localStorage.setItem('mockui-hint','1'); }catch(e){} }
  };
  var now=parts.filter(function(p){ return !p.closest('.mk-round'); });
  var tabbed=now.filter(function(p){ return p.querySelector('.mk-pick'); }).length>1;
  if(tabbed){
    var nav=document.createElement('div'); nav.className='mk-tabs';
    now.forEach(function(p){
      var b=document.createElement('button');
      b.type='button'; b.textContent=tagOf(p); if(p.classList.contains('mk-best')){ b.className='mk-best'; cur=home=frameOf(p); }
      b.addEventListener('click',function(){ at(frameOf(p)); reveal(); touch(); });
      nav.appendChild(b); tabs[parts.indexOf(p)]=b;
    });
    card.insertBefore(nav,parts[0]); card.parentNode.classList.add('mk-tabbed');
  }
  /* Earlier rounds: one row at the end of the card, under the pick, so it never reads as the card's title. A button
     per option puts that option's frame beside the current ones and its part in the card; pressed again, or a current
     frame or tab, takes it away. */
  if(rounds.length){
    var row=document.createElement('div'); row.className='mk-rounds';
    rounds.forEach(function(r){
      var g=document.createElement('span'), n=document.createElement('b'); n.textContent=r.dataset.round; g.appendChild(n);
      all('.mk-about',r).forEach(function(p){
        var b=document.createElement('button'), i=frameOf(p);
        b.type='button'; b.textContent=tagOf(p); b.setAttribute('aria-pressed',false);
        b.addEventListener('click',function(){ at(i===cur?home:i); reveal(); touch(); });
        g.appendChild(b); chips[parts.indexOf(p)]=b;
      });
      row.appendChild(g);
    });
    card.appendChild(row);
  }
  if(hint&&tabbed&&!learnt()) nav.after(hint); else if(hint){ hint.remove(); hint=null; }   /* one option: nothing to touch */
  if(tabbed||rounds.length){
    grid.addEventListener('click',function(e){
      var o=e.target.closest('.mk-opt,.mk-flows>.mk-flow'), i=opts.indexOf(o);
      if(i>-1){ at(i===cur&&isOld(o)?home:i); touch(); }
    });
    /* A frame and its tab, or its round's button, light up together under the cursor. */
    parts.forEach(function(p,j){
      var t=tabs[j]||chips[j], o=opts[frameOf(p)], hot=function(v){ return function(){ t.classList.toggle('mk-hot',v); o.classList.toggle('mk-hot',v); }; };
      if(t&&o) [t,o].forEach(function(e){ e.addEventListener('mouseenter',hot(true)); e.addEventListener('mouseleave',hot(false)); });
    });
    at(cur);   /* the card is shorter now */
  }

  /* Tweaks: a button sets its group's CSS variable on the option it belongs to; in the decision
     card, on the frame its part speaks for. A group outside every option is a view: every frame at once. */
  all('.mk-tweak button').forEach(function(b){
    b.addEventListener('click',function(){
      var t=b.closest('.mk-tweak'), own=b.closest('.mk-opt,.mk-flow'), about=b.closest('.mk-about');
      var to=own?[own]:all('.mk-opt,.mk-flow').filter(function(o){ return !about||o.dataset.mk===about.dataset.mk; });
      if(!own&&!about) to.push(root);
      to.forEach(function(o){ o.style.setProperty(t.dataset.var,b.dataset.v); });
      all('button',t).forEach(function(x){ x.setAttribute('aria-pressed',x===b); });
      fit(); if(on) level();   /* a view can change the height of a step */
    });
  });

  /* Pick: the option's name and each decision tweak as it stands (a tweak has a star, a view does not). */
  function copy(s){
    function old(){ var a=document.createElement('textarea'); a.value=s; document.body.appendChild(a); a.select(); document.execCommand('copy'); a.remove(); }
    if(navigator.clipboard) navigator.clipboard.writeText(s).catch(old); else old();
  }
  all('.mk-pick').forEach(function(b){
    var label=b.textContent;
    b.addEventListener('click',function(){
      /* A pick outside every part is a plan's (references/audit.md): every step's tweaks, each after its tag. */
      var o=b.closest('.mk-about,.mk-opt,.mk-flow'), steps=o?[o]:all('.mk-about',card), parts=[];
      steps.forEach(function(s){
        var set=[];
        all('.mk-tweak',s).forEach(function(t){
          var got=t.querySelector('[aria-pressed=true]');
          /* a tweak that is not on screen is not part of the pick */
          if(got&&t.offsetParent&&t.querySelector('[data-rec]')) set.push(t.querySelector('span').textContent.trim()+' '+got.textContent.trim());
        });
        if(set.length) parts.push((o?'':tagOf(s)+' ')+set.join(', '));
      });
      copy(document.title+': '+(o||b).dataset.mk+(parts.length?'. '+parts.join('; '):''));
      b.textContent=b.dataset.done||label; setTimeout(function(){ b.textContent=label; },1500);
    });
  });

  /* Modes, in the bar fixed at the bottom: side by side, and the canvas. */
  var bar=document.querySelector('.mk-modes'), flip=document.querySelector('.mk-flip'), cbtn=document.querySelector('.mk-cbtn');
  if(!bar&&cbtn){   /* a board from before the bar: build it from its buttons */
    bar=document.createElement('nav'); bar.className='mk-modes'; bar.dataset.all=cbtn.dataset.all||'';
    [['grid',flip&&flip.dataset.on],['canvas',cbtn.textContent]].forEach(function(d){
      if(!d[1]) return;
      var e=document.createElement('button'); e.type='button'; e.dataset.mode=d[0]; e.textContent=d[1]; bar.appendChild(e);
    });
    document.body.appendChild(bar);
  }
  all('.mk-flip,.mk-cbtn').forEach(function(e){ e.remove(); });
  /* A board keeps the modes it can use: without mk-main there is nothing for the canvas to lay out,
     and a live board already switches on its own. Older boards carry a real-size mode: it is gone. */
  var can={grid:1,canvas:page&&page.querySelector('.mk-main')};
  if(bar) all('[data-mode]',bar).forEach(function(b){ if(!can[b.dataset.mode]) b.remove(); });
  if(bar&&(document.querySelector('.mk-switch')||!bar.querySelector('[data-mode=canvas]'))){ bar.remove(); bar=null; }
  if(bar){
    var x=0, y=0, s=1, back=0, drag=null, g0=1, act={}, out, board;
    var apply=function(){ page.style.transform='translate('+x+'px,'+y+'px) scale('+s+')'; out.textContent=Math.round(s*100)+' %'; };
    var zoomAt=function(k,cx,cy){ var n=Math.min(3,Math.max(.05,s*k)); x=cx-(cx-x)*n/s; y=cy-(cy-y)*n/s; s=n; apply(); };
    var mid=function(k){ zoomAt(k,innerWidth/2,innerHeight/2); };
    /* The card stays at the left, out of the surface and at its size, so it reads at any zoom; the
       surface is the rest of the window. A window too narrow for both keeps the card on the surface. */
    var dock=function(d){
      if(!card) return;
      if(d&&!slot&&innerWidth-(parseFloat(getComputedStyle(root).getPropertyValue('--mk-side'))||384)-48>=400){ slot=[card.parentNode,card.nextSibling]; document.body.appendChild(card); card.classList.add('mk-dock'); }
      else if(!d&&slot){ slot[0].insertBefore(card,slot[1]); slot=null; card.classList.remove('mk-dock'); }
    }, slot=null;
    var area=function(){ var l=slot?card.getBoundingClientRect().right+24:0; return {l:l,w:innerWidth-l,h:innerHeight-24-84}; };   /* 84: the bar */
    /* whole: the whole board in that part of the window. Never past real size. */
    var fitTo=function(whole){ var A=area(), w=page.offsetWidth, h=page.offsetHeight; s=Math.min(A.w/w,innerHeight/h,1); x=A.l+(A.w-w*s)/2; y=(innerHeight-h*s)/2; apply(); };
    /* a box on the surface, in surface pixels, and that box as large as the free part holds, from the top or centred */
    var box=function(e){ var r=e.getBoundingClientRect(); return {x:(r.left-x)/s,y:(r.top-y)/s,w:r.width/s,h:r.height/s}; };
    var join=function(a,b){ var l=Math.min(a.x,b.x), t=Math.min(a.y,b.y); return {x:l,y:t,w:Math.max(a.x+a.w,b.x+b.w)-l,h:Math.max(a.y+a.h,b.y+b.h)-t}; };
    var show=function(b,top){ var A=area(); s=Math.min(1,(A.w-48)/b.w,top?9:A.h/b.h); x=A.l+(A.w-b.w*s)/2-b.x*s; y=24+(top?0:(A.h-b.h*s)/2)-b.y*s; apply(); };
    /* a screen and its name above it (the frame's caption, or the step's number), as large as the window holds */
    var near=function(e){ var n=e.parentNode.querySelector('figcaption,.mk-stepn'); show(n?join(box(n),box(e)):box(e)); };
    /* It opens on the header and the frames, their full width from the top. A board far wider than tall
       (one flow lying down) would be a strip that way: it opens at the window's height, from its left. */
    var begin=function(){
      var h=page.querySelector('.mk-head'), b=grid&&(h?join(box(h),box(grid)):box(grid)), A=area();
      if(!b) fitTo(true);
      else if(b.h*Math.min(1,(A.w-48)/b.w)<A.h/2){ s=Math.min(1,A.h/b.h); x=A.l+24-b.x*s; y=24-b.y*s; apply(); }
      else show(b,true);
    };
    var mode=function(m){
      var was=on;
      if(m==='canvas'&&!was) back=scrollY;
      on=m==='canvas';
      document.body.classList.toggle('mk-con',on);
      all('[data-mode]',bar).forEach(function(b){ b.setAttribute('aria-pressed',b.dataset.mode===m); });
      if(on){ page.style.maxWidth=''; dock(true); level(); s=1; x=0; y=0; apply(); begin(); }   /* the canvas is as wide as its content; begin measures it at real size */
      else { dock(false); page.style.transform=''; fit(); if(was) scrollTo(0,back); }
    };
    /* Canvas: the board on one surface beside its card, frames up to real size. Two fingers or a drag
       pan it; a pinch, or cmd/ctrl with the wheel, zooms at the cursor; a click on a frame chooses it
       in the card and brings it close. Its controls join the bar while it is open.
       Keys: 0 all, 1 real size, + and -, Esc back to the page. */
    if(bar.querySelector('[data-mode=canvas]')){
      board=document.createElement('div'); board.className='mk-board'; page.parentNode.insertBefore(board,page); board.appendChild(page); page.classList.add('mk-world');
      [['i'],['button','fit',(bar.dataset.all||'View all')+' · 0'],['button','real','100 % · 1'],['button','out','−'],['output'],['button','in','+']].forEach(function(d){
        var e=document.createElement(d[0]); e.className='mk-c';
        if(d[1]){ e.type='button'; e.dataset.c=d[1]; e.textContent=d[2]; }
        bar.appendChild(e);
      });
      out=bar.querySelector('output');
      act={fit:function(){ fitTo(true); },real:function(){ mid(1/s); },'in':function(){ mid(1.25); },out:function(){ mid(.8); }};
      board.addEventListener('wheel',function(e){
        if(!on) return; e.preventDefault();
        if(e.ctrlKey||e.metaKey) zoomAt(Math.exp(-e.deltaY*.01),e.clientX,e.clientY); else { x-=e.deltaX; y-=e.deltaY; apply(); }
      },{passive:false});
      /* Safari sends a pinch as gesture events. */
      board.addEventListener('gesturestart',function(e){ if(on){ e.preventDefault(); g0=s; } });
      board.addEventListener('gesturechange',function(e){ if(on){ e.preventDefault(); zoomAt(g0*e.scale/s,e.clientX,e.clientY); } });
      board.addEventListener('pointerdown',function(e){
        if(!on||e.target.closest('button,summary,a,.mk-help')) return;
        drag={x:e.clientX-x,y:e.clientY-y,cx:e.clientX,cy:e.clientY}; board.classList.add('mk-drag'); try{ board.setPointerCapture(e.pointerId); }catch(x){}   /* a pen or a released pointer cannot be captured */
      });
      board.addEventListener('pointermove',function(e){ if(!drag) return; x=e.clientX-drag.x; y=e.clientY-drag.y; apply(); });
      /* a press that did not drag is a click: on a frame, it chooses that option and brings its screen close */
      board.addEventListener('pointerup',function(e){
        if(!drag||Math.abs(e.clientX-drag.cx)+Math.abs(e.clientY-drag.cy)>4) return;
        var t=document.elementFromPoint(e.clientX,e.clientY), o=t&&t.closest('.mk-opt,.mk-flows>.mk-flow'), sc=t&&t.closest('.mk-screen');
        if(o) o.click();
        if(sc) near(sc);
        /* a plan has no tabs: the frame's step comes into view in the card instead */
        var p=o&&!tabbed&&slot&&parts.filter(function(p){ return p.dataset.mk===o.dataset.mk; })[0];
        if(p) card.scrollTop=p.offsetTop-18;
      });
      ['pointerup','pointercancel'].forEach(function(n){ board.addEventListener(n,function(){ drag=null; board.classList.remove('mk-drag'); }); });
    }
    /* A mode's button, pressed again, goes back to the page. So does Esc. */
    bar.addEventListener('click',function(e){
      var b=e.target.closest('button'); if(!b) return;
      if(b.dataset.mode) mode(b.getAttribute('aria-pressed')==='true'?'grid':b.dataset.mode); else if(act[b.dataset.c]) act[b.dataset.c]();
    });
    document.addEventListener('keydown',function(e){
      if(e.metaKey||e.ctrlKey||e.altKey||!on) return;
      var k=e.key, a=act[{'0':'fit','1':'real','+':'in','=':'in','-':'out'}[k]];
      if(k==='Escape') mode('grid'); else if(a) a(); else return;
      e.preventDefault();
    });
    mode('grid');
  }

  /* Live boards: instant switch, keys 1-3. */
  var sw=document.querySelector('.mk-switch'); if(!sw) return;
  var btns=[].slice.call(sw.querySelectorAll('button'));
  function show(id){
    document.querySelectorAll('.mk-stage [data-variant]').forEach(function(v){v.hidden=v.dataset.variant!==id});
    btns.forEach(function(b){b.setAttribute('aria-current',b.dataset.show===id)});
  }
  btns.forEach(function(b){b.addEventListener('click',function(){show(b.dataset.show)})});
  document.addEventListener('keydown',function(e){var b=btns[+e.key-1]; if(b) show(b.dataset.show)});
})();
