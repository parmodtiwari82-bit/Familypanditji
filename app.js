
const log=document.getElementById('chatlog'),q=document.getElementById('question'),lang=document.getElementById('lang');
async function loadTrustStatus(){const status=document.getElementById('trustStatus'),target=document.getElementById('trustList');try{const response=await fetch('/api/trust/status');if(!response.ok)throw new Error('Trust status unavailable');const data=await response.json();status.textContent='विकास बीटा • उत्पादन रिलीज़ अभी तैयार नहीं • सभी ज्ञान सामग्री आचार्य समीक्षा के अधीन';target.replaceChildren();const rows=[['ज्ञान सामग्री',data.content_review.knowledge_entries+' विषय'],['पूजा मार्गदर्शिकाएँ',data.content_review.puja_guides+' प्रारूप'],['षोडश संस्कार',data.content_review.samskara_entries+' प्रारूप'],['इकोसिस्टम मॉड्यूल',data.modules.beta+' बीटा • '+data.modules.planned+' नियोजित'],['AI सेवा',data.ai_provider_configured?'Provider configured':'स्थानीय fallback सक्रिय']];for(const [name,value] of rows){const card=document.createElement('article');card.className='tile';card.style.cursor='default';const title=document.createElement('b');title.textContent=name;const detail=document.createElement('p');detail.className='hint';detail.textContent=value;card.append(title,detail);target.append(card)}}catch(error){status.textContent='विकास स्थिति अभी उपलब्ध नहीं है।'}}
loadTrustStatus();
async function loadReleaseReadiness(){const status=document.getElementById('releaseStatus'),target=document.getElementById('releaseChecklist');try{const response=await fetch('/api/release/readiness');if(!response.ok)throw new Error('Release readiness unavailable');const data=await response.json();status.textContent=data.production_release_ready?'सभी लॉन्च जाँच सफल — उत्पादन रिलीज़ के लिए तैयार':'अभी सार्वजनिक लॉन्च तैयार नहीं • '+data.checks_passed+'/'+data.checks_total+' जाँच सफल';const labels={production_environment:'Production environment',ai_provider_configured:'AI provider credentials',explicit_cors_origins:'सुरक्षित CORS origins',live_panchang_engine:'Live Panchang calculation',validated_jyotish_engine:'Validated Jyotish engine',verified_pandit_booking:'Verified Pandit booking',payment_gateway:'Payment gateway',acharya_content_signoff:'Acharya content approval',production_voice_service:'Production voice service',live_hosting_verified:'Live hosting verification'};target.replaceChildren();for(const [key,passed] of Object.entries(data.checks)){const card=document.createElement('article');card.className='tile';card.style.cursor='default';const title=document.createElement('b');title.textContent=labels[key]||key;const detail=document.createElement('p');detail.className='hint';detail.textContent=passed?'पूरा':'बाकी • वास्तविक सेवा/अनुमोदन आवश्यक';card.append(title,detail);target.append(card)}}catch(error){status.textContent='लॉन्च तैयारी की स्थिति अभी उपलब्ध नहीं है।';target.textContent=''}}
loadReleaseReadiness();
async function runGlobalSearch(){const input=document.getElementById('globalSearch'),status=document.getElementById('globalSearchStatus'),target=document.getElementById('globalSearchResults'),query=input.value.trim();if(!query){status.textContent='कृपया खोज शब्द लिखें।';target.replaceChildren();return}status.textContent='खोज जारी है…';target.replaceChildren();try{const params=new URLSearchParams({q:query,language:lang.value,limit:'30'});const response=await fetch('/api/search?'+params.toString());if(!response.ok)throw new Error('Search unavailable');const data=await response.json();status.textContent=data.total_matches+' परिणाम मिले • सभी प्रारंभिक सामग्री आचार्य समीक्षा के अधीन है';for(const item of data.results){const card=document.createElement('article');card.className='tile';card.style.cursor='default';const title=document.createElement('b');title.textContent=item.title;const kind=document.createElement('div');kind.className='hint';kind.textContent=({knowledge:'ज्ञान',mantra:'मंत्र', 'puja-guide':'पूजा मार्गदर्शिका'}[item.type]||item.type)+' • आचार्य समीक्षा अपेक्षित';const snippet=document.createElement('p');snippet.className='hint';snippet.textContent=item.snippet;const ask=document.createElement('button');ask.className='secondary';ask.textContent='इस विषय पर पूछें';ask.onclick=()=>send(item.title+' के बारे में बताइए');card.append(title,kind,snippet,ask);target.append(card)}}catch(error){status.textContent='खोज सेवा अभी उपलब्ध नहीं है।'}}
document.getElementById('globalSearchButton').onclick=runGlobalSearch;document.getElementById('globalSearch').addEventListener('keydown',e=>{if(e.key==='Enter')runGlobalSearch()});
async function loadTempleDirectory(){
 const status=document.getElementById('templeDirectoryStatus');
 const target=document.getElementById('templeDirectoryResults');
 const params=new URLSearchParams();
 for(const [key,id] of [['q','templeQuery'],['state','templeState'],['deity','templeDeity']]){
  const value=document.getElementById(id).value.trim();if(value)params.set(key,value);
 }
 status.textContent='मंदिर सूची खोजी जा रही है…';target.replaceChildren();
 try{
  const response=await fetch('/api/temples?'+params.toString());if(!response.ok)throw new Error('Temple directory unavailable');
  const data=await response.json();status.textContent=data.count+' मंदिर मिले • स्रोत: आधिकारिक मंदिर/ट्रस्ट वेबसाइट';
  for(const temple of data.temples){
   const card=document.createElement('article');card.className='tile';card.style.cursor='default';
   const title=document.createElement('b');title.textContent=temple.name_hi+' • '+temple.name_en;
   const location=document.createElement('div');location.className='hint';location.textContent=temple.city+', '+temple.state+', '+temple.country;
   const deity=document.createElement('p');deity.className='hint';deity.textContent='आराध्य: '+temple.deity;
   const services=document.createElement('p');services.className='hint';services.textContent=(temple.official_services||[]).join(' • ');
   const links=document.createElement('div');links.className='row';
   const governmentSource=String(temple.source_status||'').includes('government_portal');
   for(const [label,url] of [[governmentSource?'सरकारी आधिकारिक जानकारी':'मंदिर/ट्रस्ट पोर्टल',temple.official_website],['दर्शन/जानकारी',temple.official_information_url]]){
    try{const parsed=new URL(url);if(parsed.protocol!=='https:')continue;const link=document.createElement('a');link.href=parsed.href;link.target='_blank';link.rel='noopener noreferrer';link.textContent=label;links.append(link)}catch(error){}
   }
   const detailButton=document.createElement('button');detailButton.type='button';detailButton.className='secondary';detailButton.textContent='विस्तृत जानकारी';
   const detail=document.createElement('div');detail.className='hint';detail.hidden=true;detail.setAttribute('aria-live','polite');
   detailButton.onclick=async()=>{
    if(!detail.hidden){detail.hidden=true;detailButton.textContent='विस्तृत जानकारी';return}
    detail.hidden=false;detail.textContent='विवरण लोड हो रहा है…';detailButton.disabled=true;
    try{
     const result=await fetch('/api/temples/'+encodeURIComponent(temple.id));if(!result.ok)throw new Error('detail unavailable');
     const payload=await result.json(),item=payload.temple;detail.replaceChildren();
     const source=document.createElement('p');source.textContent='स्रोत की स्थिति: '+item.source_status;
     const checked=document.createElement('p');checked.textContent='कैटलॉग में अंतिम जाँच: '+(item.last_checked_on||payload.last_catalogue_reviewed||'तिथि उपलब्ध नहीं');
     const circuits=document.createElement('p');const circuitNames=[...(item.pilgrimage_circuits||[]),...(item.pilgrimage_circuit?[item.pilgrimage_circuit]:[])];circuits.textContent='तीर्थ-सर्किट: '+(circuitNames.join(' • ')||'विशिष्ट सर्किट टैग उपलब्ध नहीं');
     const notice=document.createElement('p');notice.textContent=payload.notice_hi||payload.source_policy;
     detail.append(source,checked,circuits,notice);
    }catch(error){detail.textContent='मंदिर का विस्तृत विवरण अभी उपलब्ध नहीं है।'}
    finally{detailButton.disabled=false}
   };
   card.append(title,location,deity,services,links,detailButton,detail);target.append(card);
  }
  if(!data.count)status.textContent='कोई मंदिर नहीं मिला। दूसरा नाम, देवता या राज्य आज़माएँ।';
 }catch(error){status.textContent='मंदिर सूची अभी उपलब्ध नहीं है। कृपया बाद में प्रयास करें।'}
}
document.getElementById('templeSearchButton').addEventListener('click',loadTempleDirectory);
for(const id of ['templeQuery','templeState','templeDeity']){
 document.getElementById(id).addEventListener('keydown',event=>{if(event.key==='Enter')loadTempleDirectory()});
}
document.getElementById('panditApplicationForm').addEventListener('submit',async event=>{
 event.preventDefault();
 const status=document.getElementById('panditApplyStatus'),button=document.getElementById('panditApplyButton');
 const values=id=>document.getElementById(id).value.trim();
 const split=id=>values(id).split(',').map(x=>x.trim()).filter(Boolean);
 const payload={
  display_name:values('applyPanditName'),contact_phone:values('applyPanditPhone'),
  city:values('applyPanditCity'),state:values('applyPanditState'),country:'India',
  service_categories:split('applyPanditServices'),languages:split('applyPanditLanguages'),
  tradition:values('applyPanditTradition'),qualification_summary:values('applyPanditQualification'),
  biography:values('applyPanditBio'),privacy_consent:document.getElementById('applyPanditConsent').checked,
  website:values('applyPanditWebsite')
 };
 button.disabled=true;status.textContent='आवेदन जमा हो रहा है…';
 try{
  const response=await fetch('/api/pandit-applications',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
  const result=await response.json();if(!response.ok)throw new Error(result.detail||'Application unavailable');
  status.textContent='आवेदन जमा हुआ। आवेदन ID: '+result.profile_id+'। स्थिति: निजी समीक्षा लंबित। यह सत्यापन या बुकिंग की पुष्टि नहीं है।';
  event.target.reset();
 }catch(error){status.textContent='आवेदन जमा नहीं हो सका: '+(error.message||'कृपया बाद में प्रयास करें।')}
 finally{button.disabled=false}
});
async function loadPanditDirectory(){
 const status=document.getElementById('panditDirectoryStatus');
 const target=document.getElementById('panditDirectoryResults');
 const params=new URLSearchParams({status:'verified'});
 for(const [key,id] of [['city','panditCity'],['service','panditService'],['language','panditLanguage']]){
  const value=document.getElementById(id).value.trim();
  if(value)params.set(key,value);
 }
 status.textContent='सत्यापित प्रोफ़ाइलें खोजी जा रही हैं…';
 target.replaceChildren();
 try{
  const response=await fetch('/api/pandits?'+params.toString());
  if(!response.ok)throw new Error('Directory unavailable');
  const data=await response.json();
  if(data.booking_available!==false)throw new Error('Unexpected booking state');
  if(!data.pandits.length){status.textContent='इन फ़िल्टरों के लिए अभी कोई live verified पंडित प्रोफ़ाइल उपलब्ध नहीं है।';return;}
  status.textContent=data.count+' सत्यापित प्रोफ़ाइल मिलीं।';
  for(const pandit of data.pandits){
   const card=document.createElement('article');card.className='tile';card.style.cursor='default';
   const title=document.createElement('b');title.textContent=pandit.display_name;
   const location=document.createElement('div');location.className='hint';location.textContent=pandit.city+', '+pandit.state+', '+pandit.country;
   const details=document.createElement('p');details.className='hint';details.textContent=pandit.service_categories.join(' • ')+' | '+pandit.languages.join(', ');
   const tradition=document.createElement('p');tradition.className='hint';tradition.textContent='परंपरा: '+pandit.tradition+' • '+pandit.qualification_summary;
   const scope=document.createElement('p');scope.className='hint';scope.textContent=pandit.verification_scope;
   card.append(title,location,details,tradition,scope);target.append(card);
  }
 }catch(error){status.textContent='पंडित निर्देशिका अभी उपलब्ध नहीं है। कृपया बाद में प्रयास करें।'}
}
document.getElementById('panditSearchButton').addEventListener('click',loadPanditDirectory);
for(const id of ['panditCity','panditService','panditLanguage']){
 document.getElementById(id).addEventListener('keydown',event=>{if(event.key==='Enter')loadPanditDirectory()});
}
async function loadModules(){const target=document.getElementById('moduleList');try{const response=await fetch('/api/modules');if(!response.ok)throw new Error('API unavailable');const data=await response.json();target.replaceChildren();for(const module of data.modules){const card=document.createElement('article');card.className='tile';card.style.cursor='default';const title=document.createElement('b');title.textContent=module.name_hi;const english=document.createElement('div');english.className='hint';english.textContent=module.name_en;const desc=document.createElement('p');desc.className='hint';desc.textContent=module.description;const status=document.createElement('span');status.className='pill';status.style.borderColor='var(--gold)';status.style.color='var(--saffron)';status.textContent=module.status==='beta'?'बीटा संस्करण':'आगामी चरण';card.append(title,english,desc,status);target.append(card)}}catch(error){target.textContent='सेवाओं की सूची अभी उपलब्ध नहीं है।'}}
let lastAnswer='';
let isSending=false;
let activeRecognition=null;
async function loadPanchangOverview(){const target=document.getElementById('panchangList'),status=document.getElementById('panchangStatus');try{const response=await fetch('/api/panchang/overview');if(!response.ok)throw new Error('API unavailable');const data=await response.json();target.replaceChildren();const english=lang.value==='en';status.textContent='पाँच अंग • शैक्षिक परिचय • आचार्य समीक्षा अपेक्षित';for(const limb of data.limbs){const card=document.createElement('article');card.className='tile';card.style.cursor='default';const title=document.createElement('b');title.textContent=english?limb.name_en:lang.value==='sa'?limb.name_sa:limb.name_hi;const desc=document.createElement('p');desc.className='hint';desc.textContent=lang.value==='en'?limb.description_en:lang.value==='sa'?limb.description_sa:limb.description_hi;card.append(title,desc);target.append(card)}}catch(error){status.textContent='पंचांग परिचय अभी उपलब्ध नहीं है।'}}
loadPanchangOverview();
async function loadMantras(){const target=document.getElementById('mantraList'),status=document.getElementById('mantraStatus');const query=document.getElementById('mantraSearch').value.trim();const params=new URLSearchParams();if(query)params.set('q',query);status.textContent='मंत्र खोज जारी है…';try{const response=await fetch('/api/mantras?'+params.toString());if(!response.ok)throw new Error('API unavailable');const data=await response.json();target.replaceChildren();status.textContent=data.count+' मंत्र • प्रारंभिक सामग्री • आचार्य समीक्षा अपेक्षित';if(!data.mantras.length){status.textContent='कोई मंत्र नहीं मिला। दूसरा शब्द आज़माएँ।';return}for(const mantra of data.mantras){const card=document.createElement('article');card.className='tile';card.style.cursor='default';const title=document.createElement('b');title.textContent=mantra.title;const answer=document.createElement('p');answer.className='hint';answer.textContent=lang.value==='en'?mantra.text_en:lang.value==='sa'?mantra.text_sa:mantra.text_hi;const ask=document.createElement('button');ask.className='secondary';ask.type='button';ask.textContent='इस मंत्र का अर्थ पूछें';ask.onclick=()=>send(mantra.title+' का अर्थ और सही उच्चारण समझाइए');card.append(title,answer,ask);target.append(card)}}catch(error){status.textContent='मंत्र-संग्रह अभी उपलब्ध नहीं है।'}}
loadMantras();
document.getElementById("mantraSearchButton").onclick=loadMantras;document.getElementById("mantraSearch").addEventListener("keydown",e=>{if(e.key==="Enter")loadMantras()});
loadModules();
async function loadKnowledge(){const target=document.getElementById('knowledgeList'),status=document.getElementById('knowledgeStatus');const params=new URLSearchParams();const query=document.getElementById('knowledgeSearch').value.trim(),categoryFilter=document.getElementById('knowledgeCategory').value;if(query)params.set('q',query);if(categoryFilter)params.set('category',categoryFilter);status.textContent='खोज जारी है…';try{const response=await fetch('/api/knowledge/topics?'+params.toString());if(!response.ok)throw new Error('API unavailable');const data=await response.json();target.replaceChildren();status.textContent=data.count+' विषय मिले • सभी प्रारंभिक सामग्री आचार्य समीक्षा के अधीन है';if(!data.topics.length){status.textContent='कोई विषय नहीं मिला। दूसरा शब्द आज़माएँ।';return}for(const topic of data.topics){const card=document.createElement('article');card.className='tile';const title=document.createElement('b');title.textContent=topic.title;const category=document.createElement('div');category.className='hint';category.textContent=topic.category+' • आचार्य समीक्षा अपेक्षित';const answer=document.createElement('p');answer.className='hint';answer.textContent=lang.value==='en'?(topic.answer_en||topic.answer):lang.value==='sa'?(topic.answer_sa||topic.answer):topic.answer;const ask=document.createElement('button');ask.className='secondary';ask.textContent='इस विषय पर पूछें';ask.onclick=()=>send(topic.title+' के बारे में विस्तार से बताइए');card.append(title,category,answer,ask);target.append(card)}}catch(error){status.textContent='ज्ञान-संग्रह अभी उपलब्ध नहीं है।';target.textContent=''}}
document.getElementById('knowledgeSearchButton').onclick=loadKnowledge;document.getElementById('knowledgeSearch').addEventListener('keydown',e=>{if(e.key==='Enter')loadKnowledge()});document.getElementById('knowledgeCategory').onchange=loadKnowledge;lang.addEventListener('change',()=>{loadKnowledge();loadSamskaras();loadPujaGuides();
loadPujaSamagri();loadPanchangOverview();loadMantras();loadTrustStatus()});loadKnowledge();
function pujaChecklistKey(id){const day=new Date().toISOString().slice(0,10);return 'familyPanditPuja:'+day+':'+id}
function readPujaChecklist(id,count){try{const saved=JSON.parse(localStorage.getItem(pujaChecklistKey(id))||'[]');return Array.from({length:count},(_,i)=>saved[i]===true)}catch(error){return Array(count).fill(false)}}
function savePujaChecklist(id,values){try{localStorage.setItem(pujaChecklistKey(id),JSON.stringify(values));return true}catch(error){return false}}
function pujaSamagriStorageKey(id){return 'familyPanditSamagri:'+new Date().toISOString().slice(0,10)+':'+id}
function readPujaSamagriChecks(id,count){try{const values=JSON.parse(localStorage.getItem(pujaSamagriStorageKey(id))||'[]');return Array.from({length:count},(_,i)=>values[i]===true)}catch(error){return Array(count).fill(false)}}
async function loadPujaSamagri(){
 const target=document.getElementById('pujaSamagriList'),status=document.getElementById('pujaSamagriStatus');
 const q=document.getElementById('pujaSamagriSearch').value.trim(),category=document.getElementById('pujaSamagriCategory').value;
 const params=new URLSearchParams();if(q)params.set('q',q);if(category)params.set('category',category);
 status.textContent='सामग्री सूची लोड हो रही है…';target.replaceChildren();
 try{
  const response=await fetch('/api/puja-samagri?'+params.toString());if(!response.ok)throw new Error('catalogue unavailable');
  const data=await response.json();status.textContent=lang.value==='en'?data.count+' puja checklists • Starter lists; follow your family tradition.':data.count+' पूजा चेकलिस्ट • '+data.note_hi;
  for(const entry of data.checklists){
   const card=document.createElement('article');card.className='tile';card.style.cursor='default';
   const title=document.createElement('b');title.textContent=lang.value==='en'?entry.title_en:entry.title_hi;
   const note=document.createElement('p');note.className='hint';note.textContent=lang.value==='en'?(entry.tradition_note_en||'Materials may vary by family and regional tradition.'):(entry.tradition_note_hi||data.note_hi);
   const list=document.createElement('ul'),checks=readPujaSamagriChecks(entry.id,entry.items.length),progress=document.createElement('p');progress.className='hint';progress.setAttribute('aria-live','polite');
   const update=()=>{const done=checks.filter(Boolean).length;progress.textContent=lang.value==='en'?'Prepared: '+done+'/'+entry.items.length+' items':'तैयारी: '+done+'/'+entry.items.length+' सामग्री';};
   entry.items.forEach((material,index)=>{
    const li=document.createElement('li'),label=document.createElement('label'),input=document.createElement('input');
    input.type='checkbox';input.checked=checks[index];input.style.marginRight='8px';
    const optional=lang.value==='en'?(material.optional?' • optional':' • on checklist'):(material.optional?' • वैकल्पिक':' • आवश्यक सूची');
    const quantity=lang.value==='en'?(material.quantity_hint_en||'As appropriate'):material.quantity_hint_hi;
    label.append(input,document.createTextNode((lang.value==='en'?material.name_en:material.name_hi)+optional+' — '+quantity));
    input.onchange=()=>{checks[index]=input.checked;try{localStorage.setItem(pujaSamagriStorageKey(entry.id),JSON.stringify(checks));}catch(error){}update();};
    li.className='hint';li.append(label);list.append(li);
   });
   update();card.append(title,note,progress,list);target.append(card);
  }
  if(!data.count)status.textContent=lang.value==='en'?'No checklist found. Try another search term.':'इस खोज से कोई चेकलिस्ट नहीं मिली। दूसरा शब्द आज़माएँ।';
 }catch(error){status.textContent=lang.value==='en'?'Puja materials are temporarily unavailable. Please try again shortly.':'पूजा सामग्री सूची अभी उपलब्ध नहीं है। कृपया कुछ देर बाद पुनः प्रयास करें।';}
}
document.getElementById('pujaSamagriSearchButton').onclick=loadPujaSamagri;
document.getElementById('pujaSamagriSearch').addEventListener('keydown',event=>{if(event.key==='Enter')loadPujaSamagri()});
document.getElementById('pujaSamagriCategory').onchange=loadPujaSamagri;
async function loadPujaGuides(){const target=document.getElementById('pujaList'),status=document.getElementById('pujaStatus');try{const response=await fetch('/api/puja-guides');if(!response.ok)throw new Error('API unavailable');const data=await response.json();target.replaceChildren();status.textContent=data.count+' मार्गदर्शिकाएँ • Draft / आचार्य समीक्षा अपेक्षित';for(const item of data.guides){const card=document.createElement('article');card.className='tile';card.style.cursor='default';const title=document.createElement('b');title.textContent=lang.value==='en'?item.title_en:item.title_hi;const summary=document.createElement('p');summary.className='hint';summary.textContent=lang.value==='en'?item.summary_en:item.summary_hi;const list=document.createElement('ol'),steps=lang.value==='en'?item.steps_en:item.steps_hi,checks=readPujaChecklist(item.id,steps.length),progress=document.createElement('p');progress.className='hint';progress.setAttribute('aria-live','polite');const updateProgress=()=>{const done=checks.filter(Boolean).length;progress.textContent='आज की तैयारी: '+done+'/'+steps.length+' चरण पूरे';};steps.forEach((step,index)=>{const li=document.createElement('li'),label=document.createElement('label'),input=document.createElement('input');input.type='checkbox';input.checked=checks[index];input.setAttribute('aria-label','चरण पूरा: '+step);input.style.marginRight='8px';input.onchange=()=>{checks[index]=input.checked;savePujaChecklist(item.id,checks);updateProgress()};label.append(input,document.createTextNode(step));li.className='hint';li.append(label);list.append(li)});updateProgress();const flag=document.createElement('span');flag.className='hint';flag.textContent='Draft • Review required';const detailButton=document.createElement('button');detailButton.type='button';detailButton.className='secondary';detailButton.textContent='विस्तृत जानकारी खोलें';const detail=document.createElement('div');detail.className='hint';detail.hidden=true;detail.setAttribute('aria-live','polite');detailButton.onclick=async()=>{if(!detail.hidden){detail.hidden=true;detailButton.textContent='विस्तृत जानकारी खोलें';return}detail.hidden=false;detail.textContent='विस्तृत जानकारी लोड हो रही है…';detailButton.disabled=true;try{const result=await fetch('/api/puja-guides/'+encodeURIComponent(item.id));if(!result.ok)throw new Error('detail unavailable');const payload=await result.json();detail.replaceChildren();const notice=document.createElement('p');notice.textContent=payload.note||'यह सामग्री प्रारूप है और आचार्य समीक्षा अपेक्षित है।';const review=document.createElement('p');review.textContent='समीक्षा स्थिति: '+payload.status;detail.append(notice,review)}catch(error){detail.textContent='विस्तृत जानकारी अभी उपलब्ध नहीं है।'}finally{detailButton.disabled=false}};card.append(title,summary,progress,list,flag,detailButton,detail);target.append(card)}}catch(error){status.textContent='पूजा मार्गदर्शिका अभी उपलब्ध नहीं है।'}}
loadPujaGuides();
async function loadSamskaras(){const target=document.getElementById('samskaraList'),status=document.getElementById('samskaraStatus');try{const response=await fetch('/api/samskaras');if(!response.ok)throw new Error('API unavailable');const data=await response.json();target.replaceChildren();status.textContent=data.samskaras.length+' संस्कार • आचार्य समीक्षा अपेक्षित';for(const item of data.samskaras){const card=document.createElement('article');card.className='tile';card.style.cursor='default';const title=document.createElement('b');title.textContent=item.number+'. '+(lang.value==='en'?item.name_en:item.name_hi);const description=document.createElement('p');description.className='hint';description.textContent=lang.value==='en'?item.description_en:item.description_hi;const flag=document.createElement('span');flag.className='hint';flag.textContent='Draft • Review required';const detailButton=document.createElement('button');detailButton.type='button';detailButton.className='secondary';detailButton.textContent='विस्तृत जानकारी खोलें';const detail=document.createElement('div');detail.className='hint';detail.hidden=true;detail.setAttribute('aria-live','polite');detailButton.onclick=async()=>{if(!detail.hidden){detail.hidden=true;detailButton.textContent='विस्तृत जानकारी खोलें';return}detail.hidden=false;detail.textContent='विस्तृत जानकारी लोड हो रही है…';detailButton.disabled=true;try{const result=await fetch('/api/samskaras/'+encodeURIComponent(item.id));if(!result.ok)throw new Error('detail unavailable');const payload=await result.json();detail.replaceChildren();const note=document.createElement('p');note.textContent=lang.value==='en'?(payload.note_en||'Draft; confirm with a qualified Acharya.'):payload.note_hi;const review=document.createElement('p');review.textContent='समीक्षा स्थिति: '+payload.status;detail.append(note,review)}catch(error){detail.textContent='विस्तृत जानकारी अभी उपलब्ध नहीं है।'}finally{detailButton.disabled=false}};card.append(title,description,flag,detailButton,detail);target.append(card)}}catch(error){status.textContent='संस्कार सूची अभी उपलब्ध नहीं है।'}}
loadSamskaras();

async function loadReviewPolicy(){const status=document.getElementById('reviewPolicyStatus'),target=document.getElementById('reviewPolicyList');try{const response=await fetch('/api/content/review-policy');if(!response.ok)throw new Error('Review policy unavailable');const data=await response.json();status.textContent='स्थिति: '+(data.approval_enabled?'Approval workflow enabled':'केवल read-only blueprint')+' • सामग्री प्रकाशित करने से पहले स्रोत और योग्य आचार्य की स्वीकृति आवश्यक';target.replaceChildren();const labels={knowledge:'ज्ञान',puja_guides:'पूजा मार्गदर्शिका',samskaras:'संस्कार',mantras:'मंत्र'};for(const [key,count] of Object.entries(data.catalogue_counts)){const card=document.createElement('article');card.className='tile';card.style.cursor='default';const title=document.createElement('b');title.textContent=labels[key]||key;const detail=document.createElement('p');detail.className='hint';detail.textContent=count===null?'गिनती उपलब्ध नहीं':'कुल '+count+' प्रारंभिक रिकॉर्ड • समीक्षा लंबित';card.append(title,detail);target.append(card)}for(const step of data.workflow){const card=document.createElement('article');card.className='tile';card.style.cursor='default';const title=document.createElement('b');title.textContent=step.step+'. '+step.label_hi;const detail=document.createElement('p');detail.className='hint';detail.textContent='अनिवार्य • अभी लागू नहीं';card.append(title,detail);target.append(card)}}catch(error){status.textContent='समीक्षा नीति अभी उपलब्ध नहीं है।';target.replaceChildren()}}
loadReviewPolicy();
// Private, device-local daily sadhana tracker. No network requests or account data.
const sadhanaKey='familyPanditJiSadhanaV1';
const sadhanaName=document.getElementById('sadhanaName'),sadhanaGoal=document.getElementById('sadhanaGoal'),sadhanaCount=document.getElementById('sadhanaCount');
const sadhanaProgress=document.getElementById('sadhanaProgress'),sadhanaBar=document.getElementById('sadhanaBar'),sadhanaDate=document.getElementById('sadhanaDate');
const localDay=()=>{const d=new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')};
let sadhanaData={date:localDay(),name:'',goal:108,count:0};
function renderSadhana(){const goal=Math.max(1,Math.min(100000,Number(sadhanaGoal.value)||108));const count=Math.max(0,Math.min(100000,Number(sadhanaCount.value)||0));sadhanaGoal.value=goal;sadhanaCount.value=count;sadhanaBar.max=goal;sadhanaBar.value=Math.min(count,goal);sadhanaProgress.textContent=count>=goal?'आज का संकल्प पूरा हुआ 🙏 '+count+'/'+goal+' जप':'आज की प्रगति: '+count+'/'+goal+' जप • '+Math.floor(count/goal*100)+'%';sadhanaDate.textContent='स्थानीय तारीख: '+localDay()+' • डेटा इसी ब्राउज़र में';}
function saveSadhana(){sadhanaData={date:localDay(),name:sadhanaName.value.trim().slice(0,80),goal:Math.max(1,Math.min(100000,Number(sadhanaGoal.value)||108)),count:Math.max(0,Math.min(100000,Number(sadhanaCount.value)||0))};try{localStorage.setItem(sadhanaKey,JSON.stringify(sadhanaData));sadhanaProgress.textContent='संकल्प इस डिवाइस पर सेव हो गया।';}catch(error){sadhanaProgress.textContent='ब्राउज़र में सेव नहीं हो पाया; प्राइवेट मोड/स्टोरेज सेटिंग जाँचें।'}renderSadhana();}
try{const saved=JSON.parse(localStorage.getItem(sadhanaKey)||'null');if(saved&&typeof saved==='object'){sadhanaName.value=String(saved.name||'').slice(0,80);if(saved.date===localDay()){sadhanaGoal.value=Math.max(1,Math.min(100000,Number(saved.goal)||108));sadhanaCount.value=Math.max(0,Math.min(100000,Number(saved.count)||0));}}}catch(error){/* Start with a clean local tracker if stored data is unreadable. */}
document.getElementById('sadhanaAdd').onclick=()=>{sadhanaCount.value=Math.min(100000,(Number(sadhanaCount.value)||0)+1);saveSadhana()};
document.getElementById('sadhanaAdd108').onclick=()=>{sadhanaCount.value=Math.min(100000,(Number(sadhanaCount.value)||0)+108);saveSadhana()};
document.getElementById('sadhanaSave').onclick=saveSadhana;
document.getElementById('sadhanaReset').onclick=()=>{sadhanaCount.value=0;saveSadhana()};
document.getElementById('sadhanaClear').onclick=()=>{if(!window.confirm('इस ब्राउज़र में सेव किया साधना-संकल्प डेटा मिटाएँ?'))return;try{localStorage.removeItem(sadhanaKey);sadhanaName.value='';sadhanaGoal.value=108;sadhanaCount.value=0;sadhanaData={date:localDay(),name:'',goal:108,count:0};renderSadhana();sadhanaProgress.textContent='इस डिवाइस का सेव किया साधना डेटा मिटा दिया गया।'}catch(error){sadhanaProgress.textContent='डेटा मिटाया नहीं जा सका; ब्राउज़र सेटिंग जाँचें।'}};
[sadhanaName,sadhanaGoal,sadhanaCount].forEach(input=>input.addEventListener('change',()=>{renderSadhana();saveSadhana()}));
renderSadhana();

function exportLocalBackup(){
 const entries={};
 try{
  for(let i=0;i<localStorage.length;i++){
   const key=localStorage.key(i);
   if(key===sadhanaKey||/^(?:familyPanditPuja|familyPanditSamagri):\d{4}-\d{2}-\d{2}:[a-z0-9-]{1,100}$/.test(key||'')){
    const raw=localStorage.getItem(key);
    if(raw!==null)entries[key]=JSON.parse(raw);
   }
  }
  const payload={format:'family-pandit-ji-local-backup',version:1,exportedAt:new Date().toISOString(),entries};
  const blob=new Blob([JSON.stringify(payload,null,2)],{type:'application/json'});
  const url=URL.createObjectURL(blob),link=document.createElement('a');
  link.href=url;link.download='family-pandit-ji-backup-'+localDay()+'.json';
  document.body.append(link);link.click();link.remove();URL.revokeObjectURL(url);
  document.getElementById('localDataStatus').textContent='Backup file तैयार है। इसे सुरक्षित जगह रखें; इसमें आपकी निजी साधना जानकारी हो सकती है।';
 }catch(error){document.getElementById('localDataStatus').textContent='Backup नहीं बन पाया। Browser storage में मौजूद डेटा जाँचें।'}
}
function validateLocalBackup(payload){
 if(!payload||payload.format!=='family-pandit-ji-local-backup'||payload.version!==1||!payload.entries||typeof payload.entries!=='object'||Array.isArray(payload.entries))return false;
 const keys=Object.keys(payload.entries);
 if(keys.length>500)return false;
 return keys.every(key=>{
  const value=payload.entries[key];
  if(key===sadhanaKey)return value&&typeof value==='object'&&!Array.isArray(value)&&typeof value.name==='string'&&value.name.length<=80&&/^\d{4}-\d{2}-\d{2}$/.test(value.date)&&Number.isInteger(value.goal)&&value.goal>=1&&value.goal<=100000&&Number.isInteger(value.count)&&value.count>=0&&value.count<=100000;
  if(!/^(?:familyPanditPuja|familyPanditSamagri):\d{4}-\d{2}-\d{2}:[a-z0-9-]{1,100}$/.test(key))return false;
  return Array.isArray(value)&&value.length<=100&&value.every(item=>typeof item==='boolean');
 });
}
async function importLocalBackup(file){
 const status=document.getElementById('localDataStatus');
 if(!file)return;
 if(file.size>1024*1024){status.textContent='Backup file 1 MB से बड़ी है; import रोक दिया गया।';return}
 try{
  const payload=JSON.parse(await file.text());
  if(!validateLocalBackup(payload))throw new Error('Invalid backup');
  const entries=Object.entries(payload.entries);
  for(const [key,value] of entries)localStorage.setItem(key,JSON.stringify(value));
  const saved=payload.entries[sadhanaKey];
  if(saved){sadhanaName.value=saved.name;sadhanaGoal.value=saved.goal;sadhanaCount.value=saved.date===localDay()?saved.count:0;renderSadhana()}
  loadPujaGuides();
  loadPujaSamagri();
  status.textContent=entries.length+' local records restore हुए। पुराने records overwrite हो सकते हैं।';
 }catch(error){status.textContent='Backup मान्य नहीं है या restore असफल हुआ। कोई बदलाव करने से पहले file जाँचें।'}
}
document.getElementById('exportLocalData').onclick=exportLocalBackup;
document.getElementById('importLocalData').onclick=()=>document.getElementById('localDataFile').click();
document.getElementById('localDataFile').addEventListener('change',event=>{importLocalBackup(event.target.files&&event.target.files[0]);event.target.value=''});
 
function add(text,who){const d=document.createElement('div');d.className='msg '+who;d.textContent=text;log.appendChild(d);log.scrollTop=log.scrollHeight}
async function send(text){if(isSending)return;const v=(text||q.value).trim();if(!v)return;if(v.length>4000){add('प्रश्न 4000 अक्षरों से छोटा रखें।','bot');return}isSending=true;const sendButton=document.getElementById('send');sendButton.disabled=true;add(v,'user');q.value='';lastAnswer='उत्तर तैयार किया जा रहा है…';const pending=(()=>{const d=document.createElement('div');d.className='msg bot';d.textContent=lastAnswer;log.appendChild(d);log.scrollTop=log.scrollHeight;return d})();
try{const response=await fetch('/api/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:v,language:lang.value})});if(!response.ok)throw new Error('API '+response.status);const data=await response.json();lastAnswer=data.answer;pending.textContent=data.answer+'\n\n('+data.mode+(data.needs_acharya_review?' • आचार्य पुष्टि अपेक्षित':'')+')'}
catch(error){pending.textContent='API से संपर्क नहीं हो पाया। कृपया वेबसाइट को backend server के URL से खोलें और API चालू होने की पुष्टि करें।';lastAnswer=pending.textContent}
finally{isSending=false;sendButton.disabled=false}}
document.getElementById('send').onclick=()=>send();q.addEventListener('keydown',e=>{if(e.key==='Enter')send()});
document.querySelectorAll('[data-prompt]').forEach(b=>b.onclick=()=>send(b.dataset.prompt));
const voiceChoice=document.getElementById('voiceChoice');
function refreshVoiceChoices(){if(!('speechSynthesis'in window))return;const selected=voiceChoice.value;const voices=speechSynthesis.getVoices();voiceChoice.replaceChildren(new Option('डिवाइस की उपयुक्त आवाज़','auto'));for(const voice of voices){const option=new Option(voice.name+' ('+voice.lang+')',voice.voiceURI);voiceChoice.append(option)}if([...voiceChoice.options].some(option=>option.value===selected))voiceChoice.value=selected}
if('speechSynthesis'in window){refreshVoiceChoices();speechSynthesis.addEventListener?.('voiceschanged',refreshVoiceChoices)}
document.getElementById('read').onclick=()=>{if(!lastAnswer)return;if(!('speechSynthesis'in window)){document.getElementById('voiceStatus').textContent='इस ब्राउज़र में टेक्स्ट-टू-स्पीच उपलब्ध नहीं';return}speechSynthesis.cancel();const language=lang.value;const targetLang=language==='en'?'en':language==='sa'?'sa':'hi';const u=new SpeechSynthesisUtterance(lastAnswer);u.lang=language==='en'?'en-IN':language==='sa'?'sa-IN':'hi-IN';u.rate=.82;u.pitch=.72;const voices=speechSynthesis.getVoices();const manuallySelected=voiceChoice.value!=='auto'?voices.find(v=>v.voiceURI===voiceChoice.value):null;const candidates=voices.filter(v=>v.lang.toLowerCase().startsWith(targetLang));const fallback=language==='sa'?voices.filter(v=>v.lang.toLowerCase().startsWith('hi')):[];u.voice=manuallySelected||(candidates.find(v=>v.default)||candidates[0])||fallback[0]||voices.find(v=>v.default)||null;u.onstart=()=>document.getElementById('voiceStatus').textContent='उत्तर सुनाया जा रहा है';u.onend=()=>document.getElementById('voiceStatus').textContent='आवाज़ तैयार • '+(u.voice?u.voice.name:'डिवाइस की डिफ़ॉल्ट आवाज़');u.onerror=()=>document.getElementById('voiceStatus').textContent='आवाज़ उपलब्ध नहीं; उत्तर पढ़कर देखें';speechSynthesis.speak(u)};
document.getElementById('stop').onclick=()=>{if('speechSynthesis'in window)speechSynthesis.cancel();if(activeRecognition){activeRecognition.stop();activeRecognition=null}document.getElementById('voiceStatus').textContent='आवाज़/माइक रोक दिया गया'};
document.getElementById('shareAnswer').onclick=async()=>{const status=document.getElementById('voiceStatus');if(!lastAnswer){status.textContent='साझा करने के लिए पहले उत्तर प्राप्त करें।';return}const shareData={title:'AI Family Pandit Ji',text:lastAnswer};try{if(navigator.share){await navigator.share(shareData);status.textContent='उत्तर साझा किया गया।'}else if(navigator.clipboard?.writeText){await navigator.clipboard.writeText(lastAnswer);status.textContent='उत्तर कॉपी हो गया; अब साझा कर सकते हैं।'}else{status.textContent='इस ब्राउज़र में शेयर सुविधा उपलब्ध नहीं है।'}}catch(error){if(error.name!=='AbortError')status.textContent='उत्तर साझा नहीं हो पाया।'}};
document.getElementById('speak').onclick=()=>{const SR=window.SpeechRecognition||window.webkitSpeechRecognition;if(!SR){document.getElementById('voiceStatus').textContent='वॉइस इनपुट इस ब्राउज़र में उपलब्ध नहीं';return}if(activeRecognition){activeRecognition.stop()}const r=new SR();activeRecognition=r;r.lang=lang.value==='hi'?'hi-IN':lang.value==='sa'?'sa-IN':'en-IN';r.onstart=()=>document.getElementById('voiceStatus').textContent='आपकी बात सुन रहा हूँ…';r.onresult=e=>{const transcript=e.results?.[0]?.[0]?.transcript||'';if(transcript){q.value=transcript;send()}};r.onerror=()=>document.getElementById('voiceStatus').textContent='माइक अनुमति/वॉइस सेवा जाँचें';r.onend=()=>{if(activeRecognition===r)activeRecognition=null};try{r.start()}catch(error){activeRecognition=null;document.getElementById('voiceStatus').textContent='माइक शुरू नहीं हो पाया; दोबारा प्रयास करें'}};
let satyanarayanKatha=null;let kathaQueue=[];let kathaIndex=0;let kathaPaused=false;
function setKathaStatus(message){document.getElementById('kathaProgress').textContent=message}
function loadSatyanarayanKatha(){fetch('/api/puja-katha/satyanarayan').then(response=>{if(!response.ok)throw new Error('कथा लोड नहीं हुई');return response.json()}).then(data=>{satyanarayanKatha=data;document.getElementById('kathaNotice').textContent=data.note_hi+' आवाज़: '+data.audio_mode;const host=document.getElementById('kathaChapters');host.replaceChildren();data.chapters.forEach((chapter,index)=>{const article=document.createElement('article');article.className='tile';article.style.margin='8px 0';const heading=document.createElement('b');heading.textContent=chapter.title_hi;const paragraph=document.createElement('p');paragraph.textContent=chapter.text_hi;const button=document.createElement('button');button.type='button';button.textContent='यह अध्याय सुनें';button.onclick=()=>startKathaAt(index);article.append(heading,paragraph,button);host.append(article)});setKathaStatus('पाँचों अध्याय तैयार • स्क्रीन जागृत रखने और मीडिया नियंत्रण का समर्थन जहाँ उपलब्ध हो वहाँ सक्रिय होगा।')}).catch(error=>{document.getElementById('kathaNotice').textContent=error.message+' • सर्वर कनेक्शन जाँचें।';setKathaStatus('ऑडियो डेमो उपलब्ध नहीं')})}
function splitKathaText(text){const sentences=text.match(/[^।!?]+[।!?]?/g)||[text];const chunks=[];let current='';for(const sentence of sentences){if((current+sentence).length>220&&current){chunks.push(current);current=''}current+=sentence}if(current)chunks.push(current);return chunks}
let kathaWakeLock=null;
async function acquireKathaWakeLock(){if(!('wakeLock'in navigator)||document.visibilityState!=='visible')return;try{if(!kathaWakeLock)kathaWakeLock=await navigator.wakeLock.request('screen');kathaWakeLock.addEventListener('release',()=>{kathaWakeLock=null})}catch(error){setKathaStatus('कथा चल रही है। स्क्रीन जागृत रखने की अनुमति उपलब्ध नहीं; स्क्रीन बंद होने पर आवाज़ रुक सकती है।')}}
async function releaseKathaWakeLock(){if(kathaWakeLock){try{await kathaWakeLock.release()}catch(error){}kathaWakeLock=null}}
function setupKathaMediaSession(){if(!('mediaSession'in navigator))return;try{navigator.mediaSession.metadata=new MediaMetadata({title:'श्री सत्यनारायण व्रत कथा',artist:'AI Family Pandit Ji',album:'पूजा-कथा'});navigator.mediaSession.setActionHandler('play',()=>document.getElementById('kathaResume').click());navigator.mediaSession.setActionHandler('pause',()=>document.getElementById('kathaPause').click());navigator.mediaSession.setActionHandler('stop',()=>document.getElementById('kathaStop').click())}catch(error){}}
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'&&!kathaPaused&&kathaQueue.length)acquireKathaWakeLock()});
function speakKathaNext(){if(kathaPaused||!kathaQueue.length)return;if(kathaIndex>=kathaQueue.length){setKathaStatus('कथा का श्रवण पूरा हुआ। श्री सत्यनारायण भगवान की जय!');return}const item=kathaQueue[kathaIndex];const utterance=new SpeechSynthesisUtterance(item.text);utterance.lang='hi-IN';utterance.rate=.82;utterance.pitch=.9;const voices=speechSynthesis.getVoices();const chosen=voiceChoice.value!=='auto'?voices.find(v=>v.voiceURI===voiceChoice.value):null;utterance.voice=chosen||voices.find(v=>v.lang.toLowerCase().startsWith('hi')&&v.default)||voices.find(v=>v.lang.toLowerCase().startsWith('hi'))||null;utterance.onstart=()=>{acquireKathaWakeLock();setupKathaMediaSession();setKathaStatus(item.label+' • आवाज़ चल रही है')};utterance.onend=()=>{if(kathaPaused)return;kathaIndex++;setKathaStatus(item.label+' • '+kathaIndex+'/'+kathaQueue.length+' भाग');if(kathaIndex>=kathaQueue.length)releaseKathaWakeLock();speakKathaNext()};utterance.onerror=()=>{releaseKathaWakeLock();setKathaStatus('इस डिवाइस पर हिंदी आवाज़ उपलब्ध नहीं; भाषा/वॉइस सेटिंग जाँचें।')};speechSynthesis.speak(utterance)}
function startKathaAt(chapterIndex=0){if(!satyanarayanKatha){setKathaStatus('कथा अभी लोड हो रही है।');return}if(!('speechSynthesis'in window)){setKathaStatus('इस ब्राउज़र में टेक्स्ट-टू-स्पीच उपलब्ध नहीं।');return}speechSynthesis.cancel();kathaQueue=[];kathaIndex=0;kathaPaused=false;satyanarayanKatha.chapters.slice(chapterIndex).forEach(chapter=>splitKathaText(chapter.text_hi).forEach(text=>kathaQueue.push({text,label:chapter.title_hi})));setKathaStatus('हिंदी आवाज़ शुरू की जा रही है…');speakKathaNext()}
document.getElementById('kathaPlay').onclick=()=>startKathaAt(0);
document.getElementById('kathaPause').onclick=()=>{if('speechSynthesis'in window){speechSynthesis.pause();kathaPaused=true;releaseKathaWakeLock();setKathaStatus('कथा रोकी गई है। जारी रखें दबाएँ।')}};
document.getElementById('kathaResume').onclick=()=>{if('speechSynthesis'in window&&kathaQueue.length){kathaPaused=false;speechSynthesis.resume();if(!speechSynthesis.speaking)speakKathaNext();setKathaStatus('कथा जारी है…')}};
document.getElementById('kathaStop').onclick=()=>{if('speechSynthesis'in window)speechSynthesis.cancel();kathaPaused=true;kathaQueue=[];kathaIndex=0;releaseKathaWakeLock();setKathaStatus('कथा बंद कर दी गई है।')};
loadSatyanarayanKatha();
let deferredInstallPrompt=null;const installButton=document.getElementById('installApp'),installStatus=document.getElementById('installStatus');window.addEventListener('beforeinstallprompt',event=>{event.preventDefault();deferredInstallPrompt=event;installButton.hidden=false});installButton.onclick=async()=>{if(!deferredInstallPrompt){installStatus.textContent='ब्राउज़र मेन्यू से Add to Home Screen / Install App चुनें।';return}deferredInstallPrompt.prompt();const choice=await deferredInstallPrompt.userChoice;installStatus.textContent=choice.outcome==='accepted'?'ऐप इंस्टॉल हो गया।':'इंस्टॉलेशन अभी नहीं किया गया।';deferredInstallPrompt=null;installButton.hidden=true};window.addEventListener('appinstalled',()=>{installStatus.textContent='AI Family Pandit Ji इंस्टॉल हो गया।';installButton.hidden=true});if('serviceWorker' in navigator){window.addEventListener('load',()=>navigator.serviceWorker.register('/sw.js').catch(()=>{}))}

function localISODate(){const d=new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')}
document.getElementById('pDate').value=localISODate();
document.getElementById('kDate').value=localISODate();
const INDIA_CITY_PRESETS=[
 {id:'kanpur',name:'कानपुर / Kanpur',lat:26.4499,lon:80.3319},
 {id:'lucknow',name:'लखनऊ / Lucknow',lat:26.8467,lon:80.9462},
 {id:'varanasi',name:'वाराणसी / Varanasi',lat:25.3176,lon:82.9739},
 {id:'prayagraj',name:'प्रयागराज / Prayagraj',lat:25.4358,lon:81.8463},
 {id:'ayodhya',name:'अयोध्या / Ayodhya',lat:26.7922,lon:82.1998},
 {id:'agra',name:'आगरा / Agra',lat:27.1767,lon:78.0081},
 {id:'mathura',name:'मथुरा / Mathura',lat:27.4924,lon:77.6737},
 {id:'haridwar',name:'हरिद्वार / Haridwar',lat:29.9457,lon:78.1642},
 {id:'delhi',name:'दिल्ली / Delhi',lat:28.6139,lon:77.2090},
 {id:'jaipur',name:'जयपुर / Jaipur',lat:26.9124,lon:75.7873},
 {id:'bhopal',name:'भोपाल / Bhopal',lat:23.2599,lon:77.4126},
 {id:'ujjain',name:'उज्जैन / Ujjain',lat:23.1765,lon:75.7885},
 {id:'mumbai',name:'मुंबई / Mumbai',lat:19.0760,lon:72.8777},
 {id:'kolkata',name:'कोलकाता / Kolkata',lat:22.5726,lon:88.3639},
 {id:'chennai',name:'चेन्नई / Chennai',lat:13.0827,lon:80.2707},
 {id:'bengaluru',name:'बेंगलुरु / Bengaluru',lat:12.9716,lon:77.5946},
 {id:'hyderabad',name:'हैदराबाद / Hyderabad',lat:17.3850,lon:78.4867},
 {id:'patna',name:'पटना / Patna',lat:25.5941,lon:85.1376}
];
function bindCityPreset(selectId,latId,lonId){
 const select=document.getElementById(selectId);
 for(const city of INDIA_CITY_PRESETS){const option=document.createElement('option');option.value=city.id;option.textContent=city.name;select.append(option)}
 select.addEventListener('change',()=>{const city=INDIA_CITY_PRESETS.find(item=>item.id===select.value);if(!city)return;document.getElementById(latId).value=city.lat;document.getElementById(lonId).value=city.lon;document.getElementById(selectId==='pCity'?'pTz':'kTz').value='Asia/Kolkata'});
}
bindCityPreset('pCity','pLat','pLon');
bindCityPreset('kCity','kLat','kLon');
function showCalcLines(target,items){const box=document.getElementById(target);box.replaceChildren();for(const [label,value] of items){const line=document.createElement('div');const strong=document.createElement('strong');strong.textContent=label+': ';line.append(strong,document.createTextNode(value??'उपलब्ध नहीं'));box.append(line)}}
document.getElementById('panchangForm').addEventListener('submit',async event=>{
 event.preventDefault();const status=document.getElementById('panchangCalcStatus');const out=document.getElementById('panchangCalcResult');status.textContent='पंचांग गणना हो रही है…';out.replaceChildren();
 const params=new URLSearchParams({date:document.getElementById('pDate').value,time:document.getElementById('pTime').value,latitude:document.getElementById('pLat').value,longitude:document.getElementById('pLon').value,timezone_name:document.getElementById('pTz').value,engine:document.getElementById('pEngine').value});
 try{const response=await fetch('/api/panchang/calculate?'+params);const data=await response.json();if(!response.ok)throw new Error(data.detail||'गणना नहीं हो सकी');showCalcLines('panchangCalcResult',[['गणना इंजन',data.engine?.id],['इंजन विवरण',data.engine?.note_hi],['वार',data.weekday],['तिथि',data.tithi],['नक्षत्र',data.nakshatra],['योग',data.yoga],['करण',data.karana],['सूर्योदय',data.sunrise],['सूर्योदय गणना',data.sunrise_sunset_status],['सूर्यास्त',data.sunset],['तिथि समाप्ति',data.limb_ends_at?.tithi||'इस इंजन मोड में उपलब्ध नहीं'],['नक्षत्र समाप्ति',data.limb_ends_at?.nakshatra||'इस इंजन मोड में उपलब्ध नहीं'],['योग समाप्ति',data.limb_ends_at?.yoga||'इस इंजन मोड में उपलब्ध नहीं'],['करण समाप्ति',data.limb_ends_at?.karana||'इस इंजन मोड में उपलब्ध नहीं'],['अंग समाप्ति समय स्थिति',data.transition_times_status],['चन्द्र राशि',data.moon_sign],['सूर्य राशि',data.sun_sign],['गणना सीमा',data.accuracy_note_hi]]);status.textContent='गणना पूरी • '+data.date+' • '+data.timezone}
 catch(error){status.textContent='त्रुटि: '+error.message}
});
document.getElementById('kundliForm').addEventListener('submit',async event=>{
 event.preventDefault();const status=document.getElementById('kundliCalcStatus');status.textContent='जन्म कुंडली की गणना हो रही है…';document.getElementById('kundliCalcResult').replaceChildren();
 const payload={birth_date:document.getElementById('kDate').value,birth_time:document.getElementById('kTime').value,latitude:Number(document.getElementById('kLat').value),longitude:Number(document.getElementById('kLon').value),timezone:document.getElementById('kTz').value,engine:document.getElementById('kEngine').value};
 try{const response=await fetch('/api/kundli/calculate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});const data=await response.json();if(!response.ok)throw new Error(data.detail||'कुंडली नहीं बन सकी');const lines=[['गणना इंजन',data.engine?.id],['इंजन विवरण',data.engine?.note_hi],['जन्म समय',data.birth_datetime_local],['लग्न',data.lagna.rashi+' ('+data.lagna.longitude_degrees+'°)'],['अयनांश',data.ayanamsa+' • '+data.ayanamsa_degrees+'°']];for(const [planet,info] of Object.entries(data.planets))lines.push([planet,info.rashi+' • '+info.nakshatra+' • '+info.longitude_degrees+'°']);lines.push(['गणना सीमा',data.accuracy_note_hi]);showCalcLines('kundliCalcResult',lines);status.textContent='प्रारंभिक कुंडली तैयार • जन्म विवरण इस endpoint में सेव नहीं किया गया'}
 catch(error){status.textContent='त्रुटि: '+error.message}
});

document.getElementById('advancedJyotishButton').addEventListener('click',async()=>{
 const status=document.getElementById('advancedJyotishStatus');
 if(!document.getElementById('kundliForm').reportValidity())return;
 status.textContent='D2, D3, D7, D9, D10, D12 वर्ग कुंडली और विंशोत्तरी दशा की गणना हो रही है…';
 document.getElementById('advancedJyotishResult').replaceChildren();
 const payload={birth_date:document.getElementById('kDate').value,birth_time:document.getElementById('kTime').value,latitude:Number(document.getElementById('kLat').value),longitude:Number(document.getElementById('kLon').value),timezone:document.getElementById('kTz').value,engine:document.getElementById('kEngine').value};
 try{
  const response=await fetch('/api/jyotish/advanced',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
  const data=await response.json();if(!response.ok)throw new Error(data.detail||'उन्नत गणना नहीं हो सकी');
  const lines=[['गणना इंजन',data.engine?.id],['इंजन विवरण',data.engine?.note_hi],['जन्म नक्षत्र',data.vimshottari.birth_nakshatra],['जन्म महादशा स्वामी',data.vimshottari.birth_nakshatra_lord]];
  for(const [planet,info] of Object.entries(data.navamsa_d9))lines.push(['D9 नवांश • '+planet,info.rashi+' • '+info.nakshatra+' • '+info.longitude_degrees+'°']);
  const vargaNames={d2_hora:'D2 होरा',d3_drekkana:'D3 द्रेष्काण',d7_saptamsa:'D7 सप्तांश',d10_dashamsa:'D10 दशांश',d12_dwadasamsa:'D12 द्वादशांश'};
  for(const [chart,placements] of Object.entries(data.divisional_charts||{})){lines.push([vargaNames[chart]||chart,'ग्रहों की वर्ग-कुंडली स्थिति']);for(const [planet,info] of Object.entries(placements))lines.push([chart+' • '+planet,info.rashi+' • मूल देशांतर '+info.source_longitude_degrees+'°']);}
  for(const period of data.vimshottari.mahadasha_periods)lines.push(['महादशा '+period.lord,period.start+' से '+period.end+' • लगभग '+period.duration_years_approx+' वर्ष']);
  lines.push(['जन्म की अंतरदशा',data.vimshottari.birth_antardasha],['जन्म की प्रत्यंतरदशा',data.vimshottari.birth_pratyantardasha]);
  const birthMd=data.vimshottari.mahadasha_periods.find(period=>period.active_at_birth);
  if(birthMd){for(const period of birthMd.antardashas)lines.push(['अंतरदशा '+period.lord,period.start+' से '+period.end]);const birthAd=birthMd.antardashas.find(period=>period.active_at_birth);if(birthAd){for(const period of birthAd.pratyantardashas)lines.push(['प्रत्यंतरदशा '+period.lord,period.start+' से '+period.end]);}}
  lines.push(['गणना सीमा',data.accuracy_note_hi]);
  showCalcLines('advancedJyotishResult',lines);
  status.textContent='उन्नत विवरण तैयार • जन्म विवरण इस endpoint में सेव नहीं किया गया';
 }catch(error){status.textContent='त्रुटि: '+error.message}
});

let vastuOrientationHandler=null, vastuCameraStream=null, vastuHeadingDegrees=null, vastuLastAbsoluteAt=0;
function vastuDirection(deg){const names=['उत्तर','उत्तर-पूर्व','पूर्व','दक्षिण-पूर्व','दक्षिण','दक्षिण-पश्चिम','पश्चिम','उत्तर-पश्चिम'];return names[Math.round((((deg%360)+360)%360)/45)%8];}
function vastuSetHeading(deg,source){if(!Number.isFinite(deg))return;vastuHeadingDegrees=((deg%360)+360)%360;document.getElementById('vastuNeedle').style.transform='rotate('+vastuHeadingDegrees+'deg)';document.getElementById('vastuHeading').textContent=vastuDirection(vastuHeadingDegrees)+' • '+Math.round(vastuHeadingDegrees)+'°';document.getElementById('vastuCompassStatus').textContent=source;}
function vastuStopCompass(){if(vastuOrientationHandler){window.removeEventListener('deviceorientationabsolute',vastuOrientationHandler,true);window.removeEventListener('deviceorientation',vastuOrientationHandler,true);vastuOrientationHandler=null;}}
function vastuStopCamera(){if(vastuCameraStream){vastuCameraStream.getTracks().forEach(track=>track.stop());vastuCameraStream=null;}const video=document.getElementById('vastuCamera');if(video){video.pause();video.srcObject=null;video.style.display='none';}}
document.getElementById('vastuCompassStart').addEventListener('click',async()=>{
 const status=document.getElementById('vastuCompassStatus');
 if(!('DeviceOrientationEvent' in window)){status.textContent='इस ब्राउज़र/डिवाइस में कम्पास सेंसर उपलब्ध नहीं; मैनुअल दिशा चुनें।';return;}
 try{if(typeof DeviceOrientationEvent.requestPermission==='function'){const permission=await DeviceOrientationEvent.requestPermission();if(permission!=='granted')throw new Error('सेंसर अनुमति नहीं मिली');}
  vastuStopCompass();vastuLastAbsoluteAt=0;
  vastuOrientationHandler=e=>{
   if(e.absolute){vastuLastAbsoluteAt=Date.now();}
   else if(vastuLastAbsoluteAt&&Date.now()-vastuLastAbsoluteAt<1500){return;}
   const heading=Number.isFinite(e.webkitCompassHeading)?e.webkitCompassHeading:(Number.isFinite(e.alpha)?(360-e.alpha)%360:null);
   if(heading!==null)vastuSetHeading(heading,e.absolute?'डिवाइस सेंसर रीडिंग • चुंबकीय/डिवाइस संदर्भ; धातु और मैग्नेट से प्रभावित हो सकती है':'अनुमानित ओरिएंटेशन • सच्चे उत्तर की गारंटी नहीं; मैनुअल पुष्टि करें');
  };
  window.addEventListener('deviceorientationabsolute',vastuOrientationHandler,true);window.addEventListener('deviceorientation',vastuOrientationHandler,true);
  status.textContent='फोन को समतल रखें और धातु/मैग्नेट से दूर कैलिब्रेट करें। सेंसर रीडिंग उपलब्ध न हो तो मैनुअल दिशा चुनें।';
 }catch(err){status.textContent='कम्पास शुरू नहीं हुआ: '+err.message+'। मैनुअल दिशा चुनें।';}
});
document.getElementById('vastuManualNorth').addEventListener('change',e=>{if(e.target.value!=='')vastuSetHeading(Number(e.target.value),'मैनुअल दिशा • सेंसर माप नहीं');});
document.getElementById('vastuCameraStart').addEventListener('click',async()=>{
 const video=document.getElementById('vastuCamera'),notes=document.getElementById('vastuRoomNotes');
 if(!navigator.mediaDevices?.getUserMedia){notes.textContent='इस ब्राउज़र में कैमरा उपलब्ध नहीं। कमरे की जानकारी मैनुअली भर सकते हैं।';return;}
 try{vastuStopCamera();vastuCameraStream=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:'environment'}},audio:false});video.srcObject=vastuCameraStream;video.style.display='block';await video.play();notes.textContent='कैमरा लाइव है। ऐप अभी दृश्य को स्वतः पहचान/अपलोड नहीं करता; कमरे और दिशा की पुष्टि स्वयं करें।';}
 catch(err){vastuStopCamera();notes.textContent='कैमरा अनुमति/उपलब्धता नहीं मिली: '+err.message;}
});
document.getElementById('vastuCameraStop').addEventListener('click',()=>{vastuStopCamera();document.getElementById('vastuRoomNotes').textContent='कैमरा बंद है।';});
window.addEventListener('pagehide',()=>{vastuStopCamera();vastuStopCompass();});
document.getElementById('vastuGenerate').addEventListener('click',()=>{
 const w=Number(document.getElementById('vastuPlotWidth').value),l=Number(document.getElementById('vastuPlotLength').value),road=document.getElementById('vastuRoadSide').value,needs=document.getElementById('vastuRooms').value.trim(),north=document.getElementById('vastuManualNorth').value;
 const out=document.getElementById('vastuPlanResult');out.replaceChildren();
 if(!(w>0&&l>0&&w<=1000&&l<=1000)||!road){out.textContent='कृपया प्लॉट की सही चौड़ाई, लंबाई और सड़क की दिशा भरें।';out.style.display='block';return;}
 const provisional=north===''&&vastuHeadingDegrees===null;
 const rows=[['पूजा-स्थान','उत्तर-पूर्व (ईशान) को पारंपरिक रूप से प्राथमिकता दी जाती है; विकल्प घर की योजना पर निर्भर।'],['रसोई','दक्षिण-पूर्व (आग्नेय) एक प्रचलित पारंपरिक सुझाव; वेंटिलेशन और सुरक्षित गैस/बिजली प्राथमिक।'],['मास्टर बेडरूम','दक्षिण-पश्चिम को कई वास्तु परंपराओं में सुझाया जाता है।'],['बैठक','उत्तर/पूर्व/उत्तर-पश्चिम जैसे विकल्प प्लॉट और रोशनी के अनुसार जाँचे जा सकते हैं।'],['टॉयलेट/बाथरूम','स्थान परंपरा के अनुसार बदलता है; सीवर ढलान, वेंटिलेशन और स्वच्छता को प्राथमिकता दें।'],['सीढ़ियाँ','दिशा/स्थान के नियम अलग-अलग परंपराओं में भिन्न हैं; संरचनात्मक इंजीनियर से डिजाइन कराएँ।']];
 const heading=document.createElement('strong');heading.textContent='प्रारंभिक ज़ोनिंग सुझाव • निर्माण नक्शा नहीं';out.append(heading);
 const summary=document.createElement('p');summary.textContent='प्लॉट: '+w+' × '+l+' फीट ('+(w*l)+' वर्गफीट) • सड़क: '+road+' • जरूरतें: '+(needs||'अभी नहीं बताई गईं');out.append(summary);
 if(provisional){const warning=document.createElement('p');warning.textContent='दिशा अपुष्ट: उत्तर दिशा मैन्युअली सेट करें या कम्पास सेंसर से जाँचें। नीचे के सुझाव सामान्य पारंपरिक दिशाएँ हैं, प्लॉट पर अभी मैप नहीं किए गए।';out.append(warning);}
 const list=document.createElement('ul');for(const [label,detail] of rows){const item=document.createElement('li'),strong=document.createElement('strong');strong.textContent=label+': ';item.append(strong,document.createTextNode(detail));list.append(item);}out.append(list);
 const caveat=document.createElement('p');caveat.textContent='ये सामान्य पारंपरिक उदाहरण हैं, सार्वभौमिक नियम नहीं। अलग-अलग वास्तु ग्रंथ/परंपराएँ अलग मत दे सकती हैं। सटीक नक्शे के लिए प्रवेश, उत्तर, प्लॉट आकार, setbacks, स्थानीय भवन उपनियम और कमरे की संख्या चाहिए।';out.append(caveat);
 const next=document.createElement('p'),nextStrong=document.createElement('strong');nextStrong.textContent='अगला कदम: ';next.append(nextStrong,document.createTextNode('यह विवरण आर्किटेक्ट को दें। स्वीकृत/निर्माण योग्य ड्राइंग, संरचना, अग्नि सुरक्षा, प्लंबिंग और स्थानीय नियमों की जाँच योग्य आर्किटेक्ट/इंजीनियर से कराएँ।'));out.append(next);
 out.style.display='block';
});

// Visual Pandit Guide: local-only camera and photo preview. No image is uploaded.
(function initVisualPanditGuide(){
 const video=document.getElementById('visualCameraPreview');
 const canvas=document.getElementById('visualCaptureCanvas');
 const image=document.getElementById('visualPhotoPreview');
 const status=document.getElementById('visualGuideStatus');
 const start=document.getElementById('visualCameraStart');
 const stop=document.getElementById('visualCameraStop');
 const capture=document.getElementById('visualCapture');
 const fileInput=document.getElementById('visualPhotoFile');
 if(!video||!canvas||!image||!status||!start||!stop||!capture||!fileInput)return;
 let stream=null, objectUrl=null;
 function stopCamera(){
  if(stream){stream.getTracks().forEach(track=>track.stop());stream=null;}
  video.pause();video.srcObject=null;video.classList.add('hide');
  stop.disabled=true;capture.disabled=true;start.disabled=false;
 }
 function showImage(src){
  if(objectUrl){URL.revokeObjectURL(objectUrl);objectUrl=null;}
  image.src=src;image.classList.remove('hide');
 }
 start.addEventListener('click',async()=>{
  if(!navigator.mediaDevices||!navigator.mediaDevices.getUserMedia){
   status.textContent='इस ब्राउज़र में कैमरा उपलब्ध नहीं। फोटो चुनने का विकल्प इस्तेमाल करें।';return;
  }
  stopCamera();
  try{
   stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:'environment'}},audio:false});
   video.srcObject=stream;video.classList.remove('hide');image.classList.add('hide');
   await video.play();
   stop.disabled=false;capture.disabled=false;start.disabled=true;
   status.textContent='कैमरा चालू है। तस्वीर केवल इस डिवाइस पर रहेगी; AI दृश्य विश्लेषण अभी उपलब्ध नहीं है।';
  }catch(error){
   stopCamera();
   status.textContent=error&&error.name==='NotAllowedError'
    ?'कैमरा अनुमति नहीं मिली। ब्राउज़र सेटिंग में अनुमति दें या फोटो चुनें।'
    :'कैमरा शुरू नहीं हो पाया। HTTPS, अनुमति और डिवाइस जाँचें।';
  }
 });
 stop.addEventListener('click',()=>{stopCamera();status.textContent='कैमरा बंद कर दिया गया।';});
 capture.addEventListener('click',()=>{
  if(!stream||!video.videoWidth){status.textContent='कैमरा फ्रेम अभी तैयार नहीं है।';return;}
  canvas.width=video.videoWidth;canvas.height=video.videoHeight;
  const context=canvas.getContext('2d');
  if(!context){status.textContent='इस डिवाइस पर फोटो कैप्चर उपलब्ध नहीं है।';return;}
  context.drawImage(video,0,0);showImage(canvas.toDataURL('image/jpeg',0.88));
  status.textContent='फोटो का स्थानीय preview तैयार है। AI पहचान/निर्देश सेवा अभी कनेक्ट नहीं है; फोटो अपलोड नहीं हुई।';
 });
 fileInput.addEventListener('change',event=>{
  const chosen=event.target.files&&event.target.files[0];if(!chosen)return;
  if(!chosen.type.startsWith('image/')){status.textContent='कृपया image फ़ाइल चुनें।';fileInput.value='';return;}
  if(chosen.size>10*1024*1024){status.textContent='10 MB से छोटी फोटो चुनें।';fileInput.value='';return;}
  stopCamera();
  if(objectUrl)URL.revokeObjectURL(objectUrl);
  objectUrl=URL.createObjectURL(chosen);showImage(objectUrl);
  status.textContent='फोटो केवल इस डिवाइस पर preview हुई। AI पहचान/निर्देश अभी कनेक्ट नहीं हैं; तस्वीर अपलोड नहीं हुई।';
 });
 window.addEventListener('pagehide',()=>{stopCamera();if(objectUrl){URL.revokeObjectURL(objectUrl);objectUrl=null;}});
})(); 


// Morning Mantra Alarm playlist editor. Personal lists stay on this device only.
(function initMorningAlarmPlaylists(){
 const daySelect=document.getElementById('alarmWeekday');
 const nameInput=document.getElementById('alarmPlaylistName');
 const itemSelect=document.getElementById('alarmCatalogueItem');
 const list=document.getElementById('alarmPlaylistItems');
 const status=document.getElementById('alarmPlaylistStatus');
 const addButton=document.getElementById('alarmAddItem');
 const saveButton=document.getElementById('alarmSavePlaylist');
 const resetButton=document.getElementById('alarmResetDefault');
 const savedPlaylistSelect=document.getElementById('alarmSavedPlaylist');
 const saveTemplateButton=document.getElementById('alarmSaveTemplate');
 const loadTemplateButton=document.getElementById('alarmLoadTemplate');
 const deleteTemplateButton=document.getElementById('alarmDeleteTemplate');
 if(!daySelect||!nameInput||!itemSelect||!list||!status||!addButton||!saveButton||!resetButton||!savedPlaylistSelect||!saveTemplateButton||!loadTemplateButton||!deleteTemplateButton)return;
 const storageKey='familypanditji.morningAlarm.playlists.v1';
 const libraryKey='familypanditji.morningAlarm.library.v1';
 let catalogue=[],rotation=[],custom={},library={},currentIds=[];
 let currentDay=Number(daySelect.value);
 const labels={hi:'title_hi',en:'title_en',sa:'title_sa'};
 function titleFor(item){return item?.title_hi||item?.title_en||item?.id||'अज्ञात सामग्री';}
 function defaultFor(day){return rotation.find(x=>Number(x.weekday)===Number(day))||{playlist_title_hi:'सुबह की साधना',item_ids:[]};}
 function saveLocal(){try{localStorage.setItem(storageKey,JSON.stringify(custom));return true;}catch(_){status.textContent='इस ब्राउज़र में स्थानीय सेव उपलब्ध नहीं; सूची सेव नहीं हुई।';return false;}}
 function renderLibrary(){
  const selected=savedPlaylistSelect.value;
  savedPlaylistSelect.replaceChildren();
  const placeholder=document.createElement('option');placeholder.value='';placeholder.textContent='मेरी सूची चुनें';savedPlaylistSelect.append(placeholder);
  Object.keys(library).sort((x,y)=>x.localeCompare(y,'hi')).forEach(name=>{
   const option=document.createElement('option');option.value=name;option.textContent=name;savedPlaylistSelect.append(option);
  });
  if(Object.prototype.hasOwnProperty.call(library,selected))savedPlaylistSelect.value=selected;
 }
 function saveLibrary(){
  try{localStorage.setItem(libraryKey,JSON.stringify(library));renderLibrary();return true;}
  catch(_){status.textContent='मेरी सूची इस डिवाइस पर सेव नहीं हो सकी।';return false;}
 }
 function render(){
  list.replaceChildren();
  currentIds.forEach((id,index)=>{
   const item=catalogue.find(x=>x.id===id);if(!item)return;
   const li=document.createElement('li');
   const label=document.createElement('span');label.textContent=titleFor(item)+' ';
   li.append(label);
   const up=document.createElement('button');up.type='button';up.className='secondary';up.textContent='↑';up.setAttribute('aria-label',titleFor(item)+' ऊपर करें');up.disabled=index===0;
   up.addEventListener('click',()=>{[currentIds[index-1],currentIds[index]]=[currentIds[index],currentIds[index-1]];render();});
   const down=document.createElement('button');down.type='button';down.className='secondary';down.textContent='↓';down.setAttribute('aria-label',titleFor(item)+' नीचे करें');down.disabled=index===currentIds.length-1;
   down.addEventListener('click',()=>{[currentIds[index+1],currentIds[index]]=[currentIds[index],currentIds[index+1]];render();});
   const remove=document.createElement('button');remove.type='button';remove.className='secondary';remove.textContent='हटाएँ';remove.addEventListener('click',()=>{currentIds.splice(index,1);render();});
   li.append(up,down,remove);list.append(li);
  });
  if(!currentIds.length){const li=document.createElement('li');li.textContent='इस दिन की सूची खाली है। ऊपर से मंत्र/आरती जोड़ें।';list.append(li);}
 }
 function loadDay(day){
  currentDay=Number(day);
  const saved=custom[String(currentDay)];
  const fallback=defaultFor(currentDay);
  currentIds=(saved?Array.isArray(saved.item_ids)?saved.item_ids:[]:fallback.item_ids).filter(id=>catalogue.some(x=>x.id===id));
  nameInput.value=saved?.name||fallback.playlist_title_hi||'सुबह की साधना';
  render();
  status.textContent=saved?'आपकी इस डिवाइस पर सेव की गई कस्टम सूची खुली है।':'Family Pandit Ji की डिफ़ॉल्ट दैनिक सूची खुली है। बदलाव सेव करने पर आपकी कस्टम सूची बनेगी।';
 }
 window.addEventListener('familypanditji:alarm-data-imported',()=>{
  try{
   const savedDays=JSON.parse(localStorage.getItem(storageKey)||'{}');
   const savedLibrary=JSON.parse(localStorage.getItem(libraryKey)||'{}');
   custom=savedDays&&typeof savedDays==='object'&&!Array.isArray(savedDays)?savedDays:{};
   library=savedLibrary&&typeof savedLibrary==='object'&&!Array.isArray(savedLibrary)?savedLibrary:{};
   renderLibrary();loadDay(currentDay);
   status.textContent='क्लाउड की दिनवार और निजी सूचियाँ स्क्रीन पर अपडेट हो गई हैं।';
  }catch(_){status.textContent='क्लाउड सूचियाँ पढ़ी नहीं जा सकीं। पेज reload करके फिर प्रयास करें।';}
 });
 daySelect.addEventListener('change',()=>loadDay(daySelect.value));
 addButton.addEventListener('click',()=>{
  const id=itemSelect.value;
  if(!id)return;
  if(currentIds.includes(id)){status.textContent='यह सामग्री सूची में पहले से है।';return;}
  currentIds.push(id);render();status.textContent='सामग्री जोड़ दी गई। बदलाव सुरक्षित करने के लिए सूची सेव करें।';
 });
 saveButton.addEventListener('click',()=>{
  const name=nameInput.value.trim()||defaultFor(currentDay).playlist_title_hi||'मेरी सुबह की साधना';
  custom[String(currentDay)]={name,item_ids:[...currentIds],updated_at:new Date().toISOString()};
  if(saveLocal())status.textContent='इस डिवाइस पर '+daySelect.options[daySelect.selectedIndex].text+' की कस्टम सूची सेव हो गई।';
 });
 resetButton.addEventListener('click',()=>{
  delete custom[String(currentDay)];
  if(saveLocal())loadDay(currentDay);
 });
 saveTemplateButton.addEventListener('click',()=>{
  const name=nameInput.value.trim();
  if(!name){status.textContent='पहले अपनी सूची का नाम लिखें।';nameInput.focus();return;}
  library[name]={item_ids:[...currentIds],updated_at:new Date().toISOString()};
  if(saveLibrary())status.textContent='“'+name+'” आपकी निजी सूची के रूप में सेव हो गई। अब इसे किसी भी दिन खोलकर उस दिन के लिए सेव कर सकते हैं।';
 });
 loadTemplateButton.addEventListener('click',()=>{
  const name=savedPlaylistSelect.value,template=library[name];
  if(!template){status.textContent='अपनी सेव की गई सूची चुनें।';return;}
  currentIds=Array.isArray(template.item_ids)?template.item_ids.filter(id=>catalogue.some(x=>x.id===id)):[];
  nameInput.value=name;render();
  status.textContent='“'+name+'” खुल गई है। इसे बदलकर इस दिन के लिए सेव कर सकते हैं।';
 });
 deleteTemplateButton.addEventListener('click',()=>{
  const name=savedPlaylistSelect.value;
  if(!name||!Object.prototype.hasOwnProperty.call(library,name)){status.textContent='हटाने के लिए अपनी सूची चुनें।';return;}
  delete library[name];
  if(saveLibrary())status.textContent='“'+name+'” आपकी निजी सूची से हटा दी गई। पहले से दिन पर लगी सूची अलग बनी रहेगी।';
 });
 const exportButton=document.getElementById('alarmExportBackup');
 const importButton=document.getElementById('alarmImportBackup');
 const backupFile=document.getElementById('alarmBackupFile');
 if(exportButton&&importButton&&backupFile){
  exportButton.addEventListener('click',()=>{
   let alarmSettings={};try{alarmSettings=JSON.parse(localStorage.getItem('familypanditji.morningAlarm.settings.v1')||'{}');}catch(_){}
    const payload={format:'familypanditji-morning-alarm-backup',version:1,exported_at:new Date().toISOString(),weekday_playlists:custom,personal_playlists:library,alarm_settings:alarmSettings};
   const blob=new Blob([JSON.stringify(payload,null,2)],{type:'application/json'});
   const url=URL.createObjectURL(blob),link=document.createElement('a');
   link.href=url;link.download='familypanditji-morning-alarm-backup.json';
   document.body.append(link);link.click();link.remove();URL.revokeObjectURL(url);
   status.textContent='आपकी कस्टम दिनवार और निजी सूचियों का बैकअप डाउनलोड किया गया।';
  });
  importButton.addEventListener('click',()=>backupFile.click());
  backupFile.addEventListener('change',async()=>{
   const file=backupFile.files&&backupFile.files[0];if(!file)return;
   try{
    if(file.size>1024*1024)throw new Error('बैकअप फ़ाइल 1 MB से बड़ी है।');
    const data=JSON.parse(await file.text());
    if(!data||data.format!=='familypanditji-morning-alarm-backup'||data.version!==1)throw new Error('यह Family Pandit Ji का मान्य बैकअप नहीं है।');
    const validIds=new Set(catalogue.map(item=>item.id));
    const nextCustom={...custom},nextLibrary={...library};
    let nextAlarmSettings=null;
    if(data.alarm_settings!==undefined){const candidate=data.alarm_settings;if(!candidate||typeof candidate!=='object'||Array.isArray(candidate)||typeof candidate.enabled!=='boolean'||typeof candidate.time!=='string'||!/^([01]\d|2[0-3]):[0-5]\d$/.test(candidate.time))throw new Error('अलार्म सेटिंग का प्रारूप गलत है।');nextAlarmSettings={enabled:candidate.enabled,time:candidate.time};}
    const importedDays=data.weekday_playlists;
    if(importedDays!==undefined){
     if(!importedDays||typeof importedDays!=='object'||Array.isArray(importedDays))throw new Error('दिनवार सूची का प्रारूप गलत है।');
     for(const [day,entry] of Object.entries(importedDays)){
      if(!/^[0-6]$/.test(day)||!entry||typeof entry!=='object'||!Array.isArray(entry.item_ids)||entry.item_ids.length>100)throw new Error('दिनवार सूची में गलत डेटा है।');
      if(entry.item_ids.some(id=>typeof id!=='string'||!validIds.has(id)))throw new Error('बैकअप में ऐसी सामग्री है जो इस कैटलॉग में उपलब्ध नहीं है।');
      const name=typeof entry.name==='string'?entry.name.slice(0,60):'मेरी सुबह की साधना';
      nextCustom[day]={name,item_ids:[...entry.item_ids],updated_at:typeof entry.updated_at==='string'?entry.updated_at:new Date().toISOString()};
     }
    }
    const importedLibrary=data.personal_playlists;
    if(importedLibrary!==undefined){
     if(!importedLibrary||typeof importedLibrary!=='object'||Array.isArray(importedLibrary)||Object.keys(importedLibrary).length>100)throw new Error('निजी सूचियों का प्रारूप गलत है।');
     for(const [name,entry] of Object.entries(importedLibrary)){
      if(!name.trim()||name.length>60||['__proto__','prototype','constructor'].includes(name)||!entry||typeof entry!=='object'||Array.isArray(entry)||!Array.isArray(entry.item_ids)||entry.item_ids.length>100)throw new Error('निजी सूची में गलत डेटा है या नाम सुरक्षित नहीं है।');
      if(entry.item_ids.some(id=>typeof id!=='string'||!validIds.has(id)))throw new Error('बैकअप में ऐसी सामग्री है जो इस कैटलॉग में उपलब्ध नहीं है।');
      nextLibrary[name]={item_ids:[...entry.item_ids],updated_at:typeof entry.updated_at==='string'?entry.updated_at:new Date().toISOString()};
     }
    }
    localStorage.setItem(storageKey,JSON.stringify(nextCustom));
    localStorage.setItem(libraryKey,JSON.stringify(nextLibrary));
    if(nextAlarmSettings!==null){
     localStorage.setItem('familypanditji.morningAlarm.settings.v1',JSON.stringify(nextAlarmSettings));
     window.dispatchEvent(new Event('familypanditji:alarm-settings-imported'));
    }
    custom=nextCustom;library=nextLibrary;renderLibrary();loadDay(currentDay);
    status.textContent='बैकअप सफलतापूर्वक आयात हुआ। दिनवार सूची, निजी सूची और उपलब्ध अलार्म सेटिंग सुरक्षित रूप से लागू हुई।';
   }catch(error){status.textContent='बैकअप आयात नहीं हुआ: '+error.message;}
   finally{backupFile.value='';}
  });
 }
 fetch('/api/morning-alarm/catalogue?language=hi').then(response=>{
  if(!response.ok)throw new Error('मंत्र कैटलॉग उपलब्ध नहीं है');
  return response.json();
 }).then(data=>{
  catalogue=Array.isArray(data.items)?data.items:[];
  rotation=Array.isArray(data.default_weekly_rotation)?data.default_weekly_rotation:[];
  itemSelect.replaceChildren();
  catalogue.forEach(item=>{
   const option=document.createElement('option');option.value=item.id;option.textContent=titleFor(item)+' • '+(item.content_type||'सामग्री')+' • ऑडियो '+(item.audio_status==='available'?'उपलब्ध':'अभी उपलब्ध नहीं');
   itemSelect.append(option);
  });
  try{const stored=localStorage.getItem(storageKey);if(stored){const parsed=JSON.parse(stored);if(parsed&&typeof parsed==='object'&&!Array.isArray(parsed))custom=parsed;}}catch(_){status.textContent='पुरानी स्थानीय सूची पढ़ी नहीं जा सकी; डिफ़ॉल्ट सूची दिखाई जाएगी।';}
  try{const storedLibrary=localStorage.getItem(libraryKey);if(storedLibrary){const parsed=JSON.parse(storedLibrary);if(parsed&&typeof parsed==='object'&&!Array.isArray(parsed))library=parsed;}}catch(_){status.textContent='मेरी पुरानी सूचियाँ पढ़ी नहीं जा सकीं।';}
  renderLibrary();loadDay(currentDay);
 }).catch(error=>{status.textContent='मंत्र सूची लोड नहीं हुई: '+error.message;});
})();


// Foreground-only daily reminder and browser speech preview (not a native alarm).
(function initForegroundMantraAlarm(){
 const timeInput=document.getElementById('alarmTime');
 const enabledInput=document.getElementById('alarmEnabled');
 const saveButton=document.getElementById('alarmSaveSettings');
 const previewButton=document.getElementById('alarmPreview');
 const stopButton=document.getElementById('alarmStopAudio');
 const daySelect=document.getElementById('alarmWeekday');
 const status=document.getElementById('alarmPlaylistStatus');
 if(!timeInput||!enabledInput||!saveButton||!previewButton||!stopButton||!daySelect||!status)return;
 const settingsKey='familypanditji.morningAlarm.settings.v1';
 const playlistsKey='familypanditji.morningAlarm.playlists.v1';
 let catalogue=[],rotation=[],settings={enabled:false,time:'06:00'},lastTriggered='';
 let queue=[],speaking=false;
 function sayNext(){
  if(!queue.length){speaking=false;return;}
  if(!('speechSynthesis' in window)||typeof SpeechSynthesisUtterance==='undefined'){
   speaking=false;status.textContent='इस ब्राउज़र में वॉइस सुविधा उपलब्ध नहीं।';return;
  }
  const entry=queue.shift();
  const utterance=new SpeechSynthesisUtterance(entry.text);
  utterance.lang=entry.lang||'hi-IN';utterance.rate=0.82;utterance.pitch=0.9;
  utterance.onend=sayNext;utterance.onerror=()=>{speaking=false;status.textContent='वॉइस प्लेबैक रुक गया।';};
  window.speechSynthesis.speak(utterance);
 }
 function stopAudio(){if('speechSynthesis' in window)window.speechSynthesis.cancel();queue=[];speaking=false;}
 function getTodaysItems(){
  const day=new Date().getDay();
  let ids=[],hasCustomList=false;
  try{
   const saved=JSON.parse(localStorage.getItem(playlistsKey)||'{}');
   if(saved&&Object.prototype.hasOwnProperty.call(saved,String(day))&&Array.isArray(saved[String(day)].item_ids)){
    ids=saved[String(day)].item_ids;hasCustomList=true;
   }
  }catch(_){}
  if(!hasCustomList){
   const plan=rotation.find(x=>Number(x.weekday)===day);
   ids=plan&&Array.isArray(plan.item_ids)?plan.item_ids:[];
  }
  return ids.map(id=>catalogue.find(item=>item.id===id)).filter(Boolean);
 }
 function makeQueue(items){
  const result=[];
  items.forEach(item=>{
   const text=item.title_hi||item.title_en||item.id;
   if(text)result.push({text,lang:'hi-IN'});
  });
  return result;
 }
 function play(items){
  stopAudio();
  queue=makeQueue(items);
  if(!queue.length){status.textContent='चुनी हुई सूची में अभी सत्यापित मंत्र-पाठ उपलब्ध नहीं है। रिकॉर्डेड ऑडियो भी अभी उपलब्ध नहीं है।';return;}
  speaking=true;sayNext();
  status.textContent='ब्राउज़र की आवाज़ से केवल सूची के मंत्रों के नाम सुनाए जा रहे हैं; यह मंत्र-पाठ या रिकॉर्डेड ऑडियो नहीं है।';
 }
 function checkAlarm(){
  if(!settings.enabled||document.visibilityState!=='visible')return;
  const now=new Date(),hh=String(now.getHours()).padStart(2,'0'),mm=String(now.getMinutes()).padStart(2,'0');
  const key=now.getFullYear()+'-'+(now.getMonth()+1)+'-'+now.getDate()+' '+hh+':'+mm;
  if(hh+':'+mm!==settings.time||lastTriggered===key)return;
  lastTriggered=key;
  const items=getTodaysItems();
  if('Notification' in window&&Notification.permission==='granted'){
   try{new Notification('Family Pandit Ji — सुबह की साधना',{body:'आज की दैनिक मंत्र-सूची शुरू हो रही है।'});}catch(_){}
  }
  play(items);
 }
 function loadSavedSettings(){
  try{
   const stored=JSON.parse(localStorage.getItem(settingsKey)||'null');
   if(stored&&typeof stored==='object'){settings={enabled:stored.enabled===true,time:/^([01][0-9]|2[0-3]):[0-5][0-9]$/.test(stored.time)?stored.time:'06:00'};}
  }catch(_){}
  timeInput.value=settings.time;enabledInput.checked=settings.enabled;
 }
 loadSavedSettings();
 window.addEventListener('familypanditji:alarm-settings-imported',()=>{loadSavedSettings();checkAlarm();});
 saveButton.addEventListener('click',async()=>{
  settings={enabled:enabledInput.checked,time:timeInput.value||'06:00'};
  try{localStorage.setItem(settingsKey,JSON.stringify(settings));}
  catch(_){status.textContent='अलार्म सेटिंग इस डिवाइस पर सेव नहीं हो सकी।';return;}
  if(settings.enabled&&'Notification' in window&&Notification.permission==='default'){
   try{await Notification.requestPermission();}catch(_){}
  }
  status.textContent=settings.enabled
   ?'अलार्म सेटिंग इस डिवाइस पर सेव है। यह केवल खुले/सक्रिय वेब ऐप में समय जाँचेगा।'
   :'वेब अलार्म बंद है।';
 });
 previewButton.addEventListener('click',()=>{
  const day=Number(daySelect.value);
  let ids=[];
  try{const saved=JSON.parse(localStorage.getItem(playlistsKey)||'{}');if(saved[String(day)]&&Array.isArray(saved[String(day)].item_ids))ids=saved[String(day)].item_ids;}catch(_){}
  if(!ids.length){const plan=rotation.find(x=>Number(x.weekday)===day);ids=plan&&Array.isArray(plan.item_ids)?plan.item_ids:[];}
  play(ids.map(id=>catalogue.find(item=>item.id===id)).filter(Boolean));
 });
 stopButton.addEventListener('click',()=>{stopAudio();status.textContent='वॉइस प्लेबैक रोक दिया गया।';});
 document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')checkAlarm();});
 fetch('/api/morning-alarm/catalogue?language=hi').then(response=>{
  if(!response.ok)throw new Error('मंत्र कैटलॉग लोड नहीं हुआ');
  return response.json();
 }).then(data=>{
  catalogue=Array.isArray(data.items)?data.items:[];
  rotation=Array.isArray(data.default_weekly_rotation)?data.default_weekly_rotation:[];
  checkAlarm();
 }).catch(()=>{status.textContent='अलार्म के लिए मंत्र कैटलॉग लोड नहीं हो पाया।';});
 window.setInterval(checkAlarm,10000);
 window.addEventListener('pagehide',stopAudio);
})();


// Customer account UI. Bearer token is intentionally kept in memory, not browser storage.
(function initCustomerAccount(){
 const email=document.getElementById('accountEmail'),password=document.getElementById('accountPassword');
 const register=document.getElementById('accountRegister'),login=document.getElementById('accountLogin');
 const logout=document.getElementById('accountLogout'),removeAccount=document.getElementById('accountDelete'),upload=document.getElementById('accountSyncUpload');
 const download=document.getElementById('accountSyncDownload'),status=document.getElementById('accountStatus');
 if(!email||!password||!register||!login||!logout||!removeAccount||!upload||!download||!status)return;
 let token=null;
 const keys={
  days:'familypanditji.morningAlarm.playlists.v1',
  library:'familypanditji.morningAlarm.library.v1',
  settings:'familypanditji.morningAlarm.settings.v1'
 };
 function show(message){status.textContent=message;}
 function setSignedIn(account){
  logout.disabled=!account;removeAccount.disabled=!account;upload.disabled=!account;download.disabled=!account;
  register.disabled=!!account;login.disabled=!!account;
  show(account?'लॉगिन है: '+account.email+' • ईमेल अभी सत्यापित नहीं है।':'अभी लॉगिन नहीं है।');
 }
 async function request(path,method='GET',body){
  const headers={'Content-Type':'application/json'};
  if(token)headers.Authorization='Bearer '+token;
  const response=await fetch('/api/account'+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body)});
  let data={};try{data=await response.json();}catch(_){}
  if(!response.ok)throw new Error(data.detail||'अनुरोध पूरा नहीं हुआ।');
  return data;
 }
 async function authenticate(mode){
  const mail=email.value.trim(),pass=password.value;
  if(!mail||!pass){show('ईमेल और पासवर्ड भरें।');return;}
  register.disabled=true;login.disabled=true;
  try{
   const data=await request(mode==='register'?'/register':'/login','POST',{email:mail,password:pass});
   token=data.access_token;password.value='';
   setSignedIn(data.account);
   if(mode==='register')show('खाता बन गया। '+data.notice+' अब क्लाउड सिंक कर सकते हैं।');
  }catch(error){token=null;setSignedIn(null);show(error.message);}
  finally{register.disabled=!!token;login.disabled=!!token;}
 }
 register.addEventListener('click',()=>authenticate('register'));
 login.addEventListener('click',()=>authenticate('login'));
 logout.addEventListener('click',async()=>{
  try{await request('/logout','POST');}catch(_){}
  token=null;password.value='';setSignedIn(null);
 });
 removeAccount.addEventListener('click',async()=>{
  if(!token)return;
  const pass=password.value;
  if(!pass){show('खाता हटाने से पहले पासवर्ड बॉक्स में अपना वर्तमान पासवर्ड दोबारा भरें।');password.focus();return;}
  if(!window.confirm('क्या आप वाकई अपना Family Pandit Ji खाता स्थायी रूप से हटाना चाहते हैं? आपकी क्लाउड प्लेलिस्ट और सभी लॉगिन सत्र भी हट जाएँगे। यह कार्रवाई वापस नहीं होगी।'))return;
  removeAccount.disabled=true;
  try{
   await request('/me','DELETE',{password:pass});
   token=null;password.value='';setSignedIn(null);
   show('आपका खाता और उससे जुड़ा क्लाउड डेटा स्थायी रूप से हटा दिया गया है।');
  }catch(error){show('खाता नहीं हटाया गया: '+error.message);}
  finally{removeAccount.disabled=!token;}
 });
 upload.addEventListener('click',async()=>{
  if(!token)return;
  upload.disabled=true;
  try{
   const data={
    weekday_playlists:JSON.parse(localStorage.getItem(keys.days)||'{}'),
    personal_playlists:JSON.parse(localStorage.getItem(keys.library)||'{}'),
    alarm_settings:JSON.parse(localStorage.getItem(keys.settings)||'{}')
   };
   const result=await request('/morning-alarm','PUT',data);
   show('आपकी दिनवार और निजी मंत्र-सूचियाँ खाते में सुरक्षित सेव हो गईं। '+result.updated_at);
  }catch(error){show('क्लाउड सेव नहीं हुआ: '+error.message);}
  finally{upload.disabled=false;}
 });
 download.addEventListener('click',async()=>{
  if(!token)return;
  download.disabled=true;
  try{
   const data=await request('/morning-alarm');
   if(!data.has_saved_data){show('इस खाते में अभी कोई क्लाउड प्लेलिस्ट सेव नहीं है।');return;}
   localStorage.setItem(keys.days,JSON.stringify(data.weekday_playlists||{}));
   localStorage.setItem(keys.library,JSON.stringify(data.personal_playlists||{}));
   localStorage.setItem(keys.settings,JSON.stringify(data.alarm_settings||{}));
   window.dispatchEvent(new Event('familypanditji:alarm-data-imported'));
   window.dispatchEvent(new Event('familypanditji:alarm-settings-imported'));
   show('क्लाउड की दिनवार सूची, निजी सूचियाँ और अलार्म सेटिंग इस डिवाइस पर लागू हो गई हैं।');
  }catch(error){show('क्लाउड डेटा नहीं मिला: '+error.message);}
  finally{download.disabled=false;}
 });
 setSignedIn(null);
})();
