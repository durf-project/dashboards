import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';

const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const html=fs.readFileSync(path.join(root,'static.html'),'utf8');
const version=html.match(/name="durf-latest-release" content="([^"]+)"/)?.[1];
assert.equal(version,'2.1');
const release=JSON.parse(fs.readFileSync(path.join(root,'release.json'),'utf8'));
assert.equal(release.dashboard_version,version);assert.equal(release.storyboard_version,version);assert.equal(release.status,'release');assert.equal(release.version_url,'https://durf-project.github.io/dashboards/03-full-text-capture-v'+version+'.html');
const script=html.match(/<script id="theme3-latest-redirect">([\s\S]*?)<\/script>/)?.[1];
assert(script);
const cases=[];
for(const base of ['https://durf-project.github.io/dashboards/03-full-text-capture','https://durf-project.github.io/dashboards/03-full-text-capture.html','file:///local/notebooks/03-full-text-capture/static.html']){
 for(const suffix of ['', '?embed=taverne&detail=taverne-detail-1&taverneInstitutionSearch=University%20of%20Amsterdam#taverne-section', '?from=2021&to=2025&recordAccess=4&recordAccess=2#coverage-section']){
  const source=new URL(base+suffix);let redirected;
  const location={href:source.href,pathname:source.pathname,search:source.search,hash:source.hash,replace:target=>redirected=new URL(target)};
  vm.runInNewContext(script,{location,URL});
  const target=new URL(base.startsWith('file:')?'static-v2.1.html':'03-full-text-capture-v2.1.html',source);
  target.search=source.search;target.hash=source.hash;
  assert.equal(redirected.href,target.href);
  cases.push({source:source.href,target:target.href});
 }
}
assert(html.includes('url=03-full-text-capture-v2.1.html'));
assert(html.includes('href="03-full-text-capture-v2.1.html"'));
assert(fs.existsSync(path.join(root,'static-v2.1.html')));
assert.equal(fs.readFileSync(path.join(root,'STORYBOARD.md'),'utf8'),fs.readFileSync(path.join(root,'STORYBOARD-v2.1.md'),'utf8'));
const report={passed:true,version,cases,query_and_fragment_preserved:true,noscript_and_manual_links_aligned:true,current_storyboard_matches_versioned:true};
const run=JSON.parse(fs.readFileSync(path.join(root,'data/requirements-v2/latest.json'))).path;
fs.writeFileSync(path.join(run,'verification/latest-redirect-verification.json'),JSON.stringify(report,null,2)+'\n');
fs.copyFileSync(fileURLToPath(import.meta.url),path.join(run,'verification/test_latest_redirect.mjs'));
console.log('PASS: nine extensionless/public/local redirect cases; fallbacks and current storyboard aligned.');
