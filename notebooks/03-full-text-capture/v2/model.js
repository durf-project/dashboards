/* Explicit publication, PDF-entry and source-record grains; no inferred closed access. */
(function(root){
 'use strict';
 const accessLabels={1:'Open access',2:'Closed access',4:'Embargoed',8:'Restricted',16:'Not reported',32:'Other reported label',64:'Metadata only (source)'};
 const licenceLabels={1:'CC BY',2:'CC BY-NC',4:'CC BY-ND',8:'CC BY-NC-SA',16:'CC BY-NC-ND',32:'CC BY-SA',64:'Public domain (reported)',128:'Taverne',256:'Not reported',512:'Other reported licence',1024:'CC type unspecified'};
 const labels=(mask,dictionary)=>Object.entries(dictionary).filter(([bit])=>mask&Number(bit)).map(([,name])=>name);
 function matches(r,s){return s.repositories.has(r[1])&&s.types.has(r[3])&&(r[2]===null?s.unknownYear:r[2]>=s.from&&r[2]<=s.to);}
 function evaluate(rows,data){
  const pubs=new Map();let records=0,noDoiRecords=0;
  for(const r of rows){records+=r[6];noDoiRecords+=r[7];if(r[0]===null)continue;const p=pubs.get(r[0])||{id:r[0],flags:0,fileBits:0,licenceBits:0,records:0,publisher:-1,publisherError:false};p.flags|=r[5];p.fileBits|=r[9];p.licenceBits|=r[10];p.records+=r[6];if(r[8]===-2)p.publisherError=true;else if(r[8]>=0){if(p.publisher>=0&&p.publisher!==r[8])p.publisherError=true;else p.publisher=r[8];}pubs.set(r[0],p);}
  const t={pubs,total:pubs.size,records,noDoiRecords,pdf:0,missing:0,other:0,legacyTaverne:0,markedPdf:0,openTavernePdf:0,duplicates:0,excessRecords:0,pdfOutside:0,copies:[0,0,0],fileAccess:new Map(),licences:new Map(),publisherMissing:0,publisherErrors:0,publishers:[]};const publishers=new Map();
  for(const p of pubs.values()){
   const pdf=!!(p.flags&1),e=data.entities[p.id];if(!e)throw Error('Missing publication identity '+p.id);if(pdf!==!!p.fileBits)throw Error('PDF proxy/file-evidence bridge mismatch for publication '+p.id);
   if(pdf)t.pdf++;else t.missing++;if((p.flags&2)&&!e[1])t.other++;if(p.flags&64)t.legacyTaverne++;if(p.flags&2048)t.markedPdf++;if(p.flags&4096)t.openTavernePdf++;
   if(p.records>1)t.duplicates++;t.excessRecords+=Math.max(0,p.records-1);t.copies[Math.min(e[0],2)]++;if(!pdf&&e[0]>0)t.pdfOutside++;
   t.fileAccess.set(p.fileBits,(t.fileAccess.get(p.fileBits)||0)+1);if(pdf)t.licences.set(p.licenceBits,(t.licences.get(p.licenceBits)||0)+1);
   if(p.publisherError){t.publisherErrors++;continue;}if(p.publisher<0){t.publisherMissing++;continue;}const a=publishers.get(p.publisher)||{id:p.publisher,key:data.publishers[p.publisher][0],name:data.publishers[p.publisher][1],total:0,missing:0};a.total++;if(!pdf)a.missing++;publishers.set(p.publisher,a);
  }
  t.publishers=[...publishers.values()].sort((a,b)=>b.missing-a.missing||b.total-a.total||a.key.localeCompare(b.key));
  if(t.openTavernePdf>t.markedPdf||t.markedPdf>t.pdf)throw Error('Taverne subset invariant failed');return t;
 }
 function grouped(rows,key,data){const groups=new Map();for(const r of rows){const id=typeof key==='function'?key(r):r[key];if(!groups.has(id))groups.set(id,[]);groups.get(id).push(r);}return [...groups].map(([key,rs])=>{const {pubs,...stats}=evaluate(rs,data);return{key,...stats};});}
 function filterPopulation(rows,data,s){if((!s.fileAccess||s.fileAccess==='any')&&(!s.taverne||s.taverne==='any'))return rows;const initial=evaluate(rows,data),keep=new Set();for(const p of initial.pubs.values()){const okAccess=!s.fileAccess||s.fileAccess==='any'||(s.fileAccess==='none'?!(p.flags&1):!!(p.fileBits&Number(s.fileAccess))),okTaverne=!s.taverne||s.taverne==='any'||(s.taverne==='open'?!!(p.flags&4096):s.taverne==='marked'?!!(p.flags&2048):!!(p.flags&2048)&&!(p.flags&4096));if(okAccess&&okTaverne)keep.add(p.id);}return rows.filter(r=>keep.has(r[0]));}
 function fileEntries(cube,s,ids){const access=new Map(),licences=new Map(),licenceCodes=new Map();let total=0;for(const r of cube){if(ids&&!ids.has(r[0]))continue;if(!s.repositories.has(r[1])||!s.types.has(r[3])||(r[2]===null?!s.unknownYear:r[2]<s.from||r[2]>s.to))continue;total+=r[7];access.set(r[4],(access.get(r[4])||0)+r[7]);licences.set(r[5],(licences.get(r[5])||0)+r[7]);const key=(r[8]||[]).join(' + ')||'Not reported';licenceCodes.set(key,(licenceCodes.get(key)||0)+r[7]);}return{total,access,licences,licenceCodes};}
 const literal=v=>"'"+String(v).replaceAll("'","''")+"'";
 function where(s,data){const out=[];for(const [field,key,all] of [['repository','repositories',data.repositories.map(r=>r[0])],['publication_type','types',data.types]])if(s[key].size!==all.length)out.push(s[key].size?field+' IN ('+[...s[key]].map(i=>literal(all[i])).join(', ')+')':'FALSE /* empty '+key+' selection */');out.push('(year BETWEEN '+Number(s.from)+' AND '+Number(s.to)+(s.unknownYear?' OR year IS NULL':'')+')');const base=out.join(' AND '),conditions=[];if(s.fileAccess&&s.fileAccess!=='any')conditions.push(s.fileAccess==='none'?'(bit_or(flags)&1)=0':'(bit_or(pdf_access_bits)&'+Number(s.fileAccess)+')<>0');if(s.taverne&&s.taverne!=='any')conditions.push(s.taverne==='open'?'(bit_or(flags)&4096)<>0':s.taverne==='marked'?'(bit_or(flags)&2048)<>0':'(bit_or(flags)&2048)<>0 AND (bit_or(flags)&4096)=0');return conditions.length?base+' AND publication_key IN (SELECT publication_key FROM v2_memberships WHERE '+base+' GROUP BY publication_key HAVING '+conditions.join(' AND ')+')':base;}
 const complete=(prefix,sql)=>prefix+',\n'+sql.replace(/^\s*WITH\s+/i,'');
 root.Theme3V2Model={matches,evaluate,grouped,filterPopulation,fileEntries,labels,accessLabels,licenceLabels,literal,where,complete};
})(globalThis);
