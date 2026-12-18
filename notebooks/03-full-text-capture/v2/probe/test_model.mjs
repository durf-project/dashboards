import fs from 'node:fs';
import zlib from 'node:zlib';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import path from 'node:path';
const here=path.dirname(new URL(import.meta.url).pathname),root=path.resolve(here,'../..');
const run=JSON.parse(fs.readFileSync(path.join(root,'data/requirements-v2/latest.json'))).path;
const data=JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(run,'dashboard.json.gz'))));
vm.runInThisContext(fs.readFileSync(path.join(here,'../model.js'),'utf8'));
const M=globalThis.Theme3V2Model,all=data.repositories.map((_,i)=>i),types=data.types.map((_,i)=>i);
const state=()=>({repositories:new Set(all),types:new Set(types),from:2021,to:2025,unknownYear:false,fileAccess:'any',taverne:'any',recordAccess:new Set([0,1,2,4,8])});
const references=JSON.parse(fs.readFileSync(path.join(run,'verification/source-reference.json'))),queries=[];
for(const ref of references){
 const s=state();
 if(ref.name==='durf_partners')s.repositories=new Set(data.partner_repositories);
 if(ref.name==='amsterdam_umc')s.repositories=new Set(all.filter(i=>['pure.amsterdamumc.nl','research.vumc.nl'].includes(data.repositories[i][0])));
 if(ref.name==='vu_2021'){s.repositories=new Set(all.filter(i=>data.repositories[i][0]==='research.vu.nl'));s.from=s.to=2021;}
 if(ref.name==='journal_2025'){s.types=new Set([data.types.indexOf('Journal article')]);s.from=s.to=2025;}
 if(ref.name==='empty')s.repositories.clear();
 let rows=data.memberships.filter(r=>ref.name==='unknown_years'?r[2]===null:M.matches(r,s));
 const t=M.evaluate(rows,data),expected=ref.results.overview.rows[0];
 assert.deepEqual([t.total,t.pdf,t.markedPdf,t.openTavernePdf,t.pdfOutside],expected,ref.name);
 assert.deepEqual([...t.fileAccess].sort((a,b)=>a[0]-b[0]),ref.results.access.rows,ref.name+' file masks');
 assert.deepEqual(t.pdfCopies.map((n,i)=>[i===2?'2+':String(i),n]).filter(([,n])=>n),ref.results.redundancy.rows,ref.name+' raw PDF-bearing redundancy');
 if(ref.name==='unknown_years'){s.from=0;s.to=0;s.unknownYear=true;}
 const entries=M.fileEntries(data.file_cube,s,new Set(t.pubs.keys()));
 assert.equal(entries.total,ref.results.entries.rows[0][0],ref.name+' file entries');
 assert.deepEqual(M.accessPdf(rows,s).map(c=>[c.bit,c.publications,c.withPdf,c.withoutPdf]).sort((a,b)=>a[0]-b[0]),ref.results.source_access_pdf.rows,ref.name+' raw record/file access PDF coverage');
 const annual=M.grouped(rows,r=>JSON.stringify([data.repo_organisation[r[1]],r[2]]),data).map(g=>{const [org,year]=JSON.parse(g.key);return[data.organisations[org][0],year,g.total,g.openTavernePdf];});assert.deepEqual(annual.map(r=>JSON.stringify(r)).sort(),ref.results.taverne_institution_years.rows.map(r=>JSON.stringify(r)).sort(),ref.name+' raw annual institution Taverne');
 assert.equal(t.total,t.pdf+t.missing);assert.equal(t.pdfCopies[0],0);assert.equal(t.pdfCopies[1]+t.pdfCopies[2],t.pdf);assert.equal([...t.fileAccess.values()].reduce((a,b)=>a+b,0),t.total);
}
// Every displayed metric gets a retained SQL/UI reconciliation, including cohort filters.
for(const [name,change]of [['all',()=>{}],['partners',s=>s.repositories=new Set(data.partner_repositories)],['open_files',s=>s.fileAccess='1'],['no_pdf',s=>s.fileAccess='none'],['open_taverne',s=>s.taverne='open'],['marked_not_open',s=>s.taverne='not-open'],['closed',s=>s.fileAccess='2'],['one_year',s=>s.from=s.to=2025],['source_open',s=>s.recordAccess=new Set([1])],['source_unknown',s=>s.recordAccess=new Set([0])],['source_two',s=>s.recordAccess=new Set([1,8])],['source_none',s=>s.recordAccess.clear()]]){
 const s=state();change(s);const rows=M.filterPopulation(data.memberships.filter(r=>M.matches(r,s)),data,s),t=M.evaluate(rows,data),entry=M.fileEntries(data.file_cube,s,new Set(t.pubs.keys()));
 const expected={overview:[[t.total,t.pdf,t.missing,t.pdfOutside]],file_access:[...t.fileAccess],licences:[...t.licences],taverne:[[t.total,t.pdf,t.markedPdf,t.openTavernePdf,t.legacyTaverne]],registered_records:[[t.records,t.total]],legacy_taverne_pdf:[[[...t.pubs.values()].filter(p=>(p.flags&65)===65).length,t.pdf]],file_entries:[...entry.access],redundancy:t.pdfCopies.map((n,i)=>[i===2?'2+':String(i),n]).filter(([,n])=>n),publishers:t.publishers.map(p=>[p.key,p.total,p.missing])};
 for(const [key,col]of [['years',2],['types',3],['institutions',r=>data.repo_organisation[r[1]]]])expected[key]=M.grouped(rows,col,data).map(g=>[key==='types'?data.types[g.key]:key==='institutions'?data.organisations[g.key][0]:g.key,g.total,g.pdf]);
 expected.publisher_detail=t.publishers.map(p=>[p.key,p.total,p.missing,...[1,4,2,8,0].map(bit=>s.recordAccess.has(bit)?p.accessCounts[bit]:0)]);expected.file_licence_codes=[...entry.licenceCodes];
 expected.taverne_institution_years=M.grouped(rows,r=>JSON.stringify([data.repo_organisation[r[1]],r[2]]),data).map(g=>{const [org,year]=JSON.parse(g.key);return[data.organisations[org][0],year,g.total,g.openTavernePdf];});
 expected.source_access_pdf=M.accessPdf(rows,s).map(c=>[c.bit,c.publications,c.withPdf,c.withoutPdf]);for(const[mode,suffix]of [['institution','institutions'],['year','years']])expected['source_access_pdf_'+suffix]=M.accessPdfGroups(rows,data,s,mode).map(c=>[mode==='institution'?data.organisations[c.key][0]:c.key,c.bit,c.publications,c.withPdf,c.withoutPdf]);
 expected.publisher_years=M.grouped(rows,2,data).flatMap(y=>y.publishers.map(p=>[y.key,p.key,p.total,p.missing]));
 for(const[suffix,col]of [['years',2],['institutions',r=>data.repo_organisation[r[1]]]]){const groups=M.grouped(rows,col,data),key=g=>suffix==='years'?g.key:data.organisations[g.key][0];expected['access_'+suffix]=groups.flatMap(g=>[...g.fileAccess].map(([mask,n])=>[key(g),mask,n]));expected['redundancy_'+suffix]=groups.flatMap(g=>g.pdfCopies.map((n,i)=>[key(g),i===2?'2+':String(i),n]).filter(([, ,n])=>n));expected['taverne_'+suffix]=groups.map(g=>[key(g),g.total,g.openTavernePdf]);}
 const reports=M.accessReports(rows,data,s);expected.source_access_counts=[...reports.counts];expected.source_access_quality=[[reports.publications,reports.pairs,reports.multiple,reports.cross,reports.within]];
 for(const[key,value]of Object.entries(expected))queries.push({case:name,metric:key,sql:data.metrics[key].sql.replaceAll('$WHERE',M.where(s,data)).replaceAll('$ACCESS_TYPES',[...s.recordAccess].join(',')||'NULL'),expected:value});
}
fs.writeFileSync(path.join(run,'verification/client-sql-cases.json'),JSON.stringify(queries));
fs.copyFileSync(new URL(import.meta.url),path.join(run,'verification/test_model.mjs'));
console.log('PASS: independent source/model comparisons across '+references.length+' selections; '+queries.length+' client SQL reconciliation cases prepared.');
