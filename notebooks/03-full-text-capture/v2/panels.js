/* Layout-only split panels: no metric or source-selection transformations. */
(function(root){
 function mount(document){
  const sections=[...document.querySelectorAll('section.story')];let drag=null;
  function split(section,value,manual=false){const chart=Math.max(30,Math.min(75,Number(value)));section.style.setProperty('--chart-share',chart+'fr');section.style.setProperty('--details-share',(100-chart)+'fr');section.dataset.chartShare=String(chart);const handle=section.querySelector('.story-divider');handle.setAttribute('aria-valuenow',String(Math.round(chart)));handle.setAttribute('aria-valuetext',`Chart ${Math.round(chart)}%, details ${Math.round(100-chart)}%`);if(manual){section.dataset.userSized='true';const hint=section.querySelector('.resize-hint');hint.textContent='Drag ↔ or use arrow keys to adjust the width.';}return chart;}
  function expand(section){if(!section)return;split(section,Math.min(Number(section.dataset.chartShare||70),48));section.dataset.detailsExpanded='true';const hint=section.querySelector('.resize-hint');hint.hidden=false;hint.textContent='Expanded for reading. Drag ↔ to resize; arrow keys work too.';}
  function stop(){drag=null;document.body.classList.remove('resizing-panels');}
  for(const section of sections){const handle=section.querySelector('.story-divider');split(section,70);handle.addEventListener('pointerdown',event=>{if(event.button!==0)return;const rect=section.getBoundingClientRect();if(!rect.width)return;drag={section,start:event.clientX,share:Number(section.dataset.chartShare),width:rect.width,pointer:event.pointerId};document.body.classList.add('resizing-panels');try{handle.setPointerCapture(event.pointerId);}catch{}event.preventDefault();});handle.addEventListener('keydown',event=>{let value=Number(section.dataset.chartShare),step=event.shiftKey?10:2;if(event.key==='ArrowLeft')value-=step;else if(event.key==='ArrowRight')value+=step;else if(event.key==='Home')value=30;else if(event.key==='End')value=75;else return;split(section,value,true);event.preventDefault();});handle.addEventListener('dblclick',()=>split(section,70,true));
   for(const panel of section.querySelectorAll('.story-tools details'))panel.addEventListener('toggle',()=>{if(panel.open)expand(section);else if(!section.querySelector('.story-tools details[open]')){section.querySelector('.resize-hint').hidden=true;delete section.dataset.detailsExpanded;}});
  }
  document.addEventListener('pointermove',event=>{if(drag&&(drag.pointer===undefined||event.pointerId===undefined||event.pointerId===drag.pointer))split(drag.section,drag.share+100*(event.clientX-drag.start)/drag.width,true);});document.addEventListener('pointerup',stop);document.addEventListener('pointercancel',stop);document.defaultView?.addEventListener('blur',stop);
  return{split,expand};
 }
 root.Theme3PanelLayout={mount};
})(globalThis);
