const motion=matchMedia('(prefers-reduced-motion: no-preference)');
if(motion.matches){
  const masks=[63,6,91,79,102,109,125,7,127,111];
  document.querySelectorAll('.sign').forEach(panel=>{
    const rows=[...panel.querySelectorAll('.led')].map(svg=>({
      svg, digits:[...svg.querySelectorAll('g')], marks:svg.querySelectorAll('text,circle')
    }));
    let timers=[], ready=false, visible=false, next=0;
    function step(ms,fn){timers.push(setTimeout(fn,ms))}
    function digit(group,mask){
      group.querySelectorAll('path').forEach((p,i)=>{
        p.style.opacity=mask==null?'':mask & (1<<i)?1:.075;
      });
    }
    function marks(row,value){row.marks.forEach(el=>el.style.opacity=value)}
    function restore(){
      timers.forEach(clearTimeout);
      timers=[];
      rows.forEach(row=>{
        row.svg.style.opacity='';
        marks(row,'');
        row.digits.forEach(g=>digit(g));
      });
    }
    function refresh(){
      timers=[];
      const row=rows[next++%rows.length];
      row.digits.forEach((g,i)=>{
        step((3-i)*35,()=>{
          digit(g,0);
          if(!i)marks(row,.075);
        });
        step(165+i*45,()=>{
          if(!i)marks(row,'');
          digit(g);
        });
      });
      step(9000,refresh);
    }
    function sync(){
      if(!motion.matches||document.hidden)ready=true;
      if(!ready)return;
      restore();
      const run=visible&&motion.matches&&!document.hidden;
      panel.classList.toggle('scanning',run);
      if(run)step(9000,refresh);
    }
    function finish(){ready=true;sync()}
    step(3000,finish);
    rows.forEach((row,r)=>{
      step(105,()=>row.svg.style.opacity=.72);
      step(140,()=>row.svg.style.opacity='');
      step(350,()=>marks(row,.075));
      row.digits.forEach((g,i)=>{
        digit(g,127);
        step(350,()=>digit(g,0));
        const start=470+r*460+i*90;
        step(start,()=>{
          if(!i)marks(row,'');
          digit(g,masks[Math.floor(Math.random()*10)]);
        });
        step(start+40,()=>digit(g));
      });
    });
    step(1710,finish);
    document.addEventListener('visibilitychange',sync);
    motion.addEventListener('change',sync);
    if(document.hidden)sync();
    if('IntersectionObserver' in window){
      new IntersectionObserver(entries=>{
        visible=entries[entries.length-1].isIntersecting;
        sync();
      }).observe(panel);
    }
  });
  if('IntersectionObserver' in window){
    const observer=new IntersectionObserver(entries=>{
      let delay=0;
      for(const {target,isIntersecting} of entries){
        if(!isIntersecting)continue;
        observer.unobserve(target);
        if(!motion.matches)continue;
        if(target.matches('tr')){
          target.style.setProperty('--delay',delay+'ms');
          delay+=30;
        }
        target.classList.add('enter');
        target.addEventListener('animationend',event=>{
          if(event.target===target && event.animationName==='rise' && !target.matches('section'))target.classList.remove('enter');
        });
      }
    });
    document.querySelectorAll('.benefits,.intro,.wrap>section,.cta,tbody tr').forEach(el=>observer.observe(el));
  }
}
