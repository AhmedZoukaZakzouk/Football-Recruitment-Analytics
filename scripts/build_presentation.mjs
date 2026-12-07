// Optional: requires @oai/artifact-tool and OpenAI presentation helper runtime. Run from project root.
import fs from 'node:fs/promises';
import path from 'node:path';
import {Presentation,PresentationFile} from '@oai/artifact-tool';
import {makeSpeakerNotesParagraphs,finalizePresentation} from '/home/agent/.codex/skills/builtins/presentations/container_tools/artifact_tool_utils.mjs';
const root=path.resolve(process.env.FOOTBALL_PROJECT_ROOT||'.');
const build=path.join(root,'presentation/.build-'+Date.now());
const deck=Presentation.create({slideSize:{width:1280,height:720}});deck.theme.defaultFont='DejaVu Sans';
const master=deck.masters.add('Recruitment review');
const layout=deck.layouts.add('Review body');layout.setParentLayoutId(master.id);
layout.placeholders.add({type:'title',index:0,geometry:'textbox',position:{left:64,top:35,width:1152,height:100},fill:'none',line:{style:'solid',fill:'none',width:0}});
layout.placeholders.add({type:'subtitle',index:0,geometry:'textbox',position:{left:64,top:140,width:1152,height:55},fill:'none',line:{style:'solid',fill:'none',width:0}});
const cover=deck.layouts.add('Review cover');cover.setParentLayoutId(master.id);
cover.placeholders.add({type:'title',index:0,geometry:'textbox',position:{left:75,top:155,width:1110,height:180},fill:'none',line:{style:'solid',fill:'none',width:0}});
cover.placeholders.add({type:'subtitle',index:0,geometry:'textbox',position:{left:75,top:355,width:1110,height:110},fill:'none',line:{style:'solid',fill:'none',width:0}});
const story=JSON.parse(await fs.readFile(root+'/presentation/storyboard.json','utf8'));const summary=JSON.parse(await fs.readFile(root+'/output/review/summary.json','utf8'));
function text(slide,name,value,x,y,w,h,size=24,color='#172C3B',bold=false){let s=slide.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{style:'solid',fill:'none',width:0}});s.text=value;s.text.style={fontFamily:'DejaVu Sans',fontSize:`${size}pt`,color,bold};return s}
for(const r of story){const s=deck.slides.add();s.setLayout(r.slide===1?cover:layout);s.background.fill=r.slide===1?'#174A6E':'#FFFFFF';s.placeholders.addFromLayout();let title=s.placeholders.getItem('title');title.position=r.slide===1?{left:75,top:155,width:1110,height:180}:{left:64,top:35,width:1152,height:100};title.name='Title';title.text=r.title;title.text.style={fontFamily:'DejaVu Sans',fontSize:r.slide===1?'36pt':'26pt',bold:true,color:r.slide===1?'#FFFFFF':'#174A6E'};let sub=s.placeholders.getItem('subtitle');sub.position=r.slide===1?{left:75,top:355,width:1110,height:110}:{left:64,top:140,width:1152,height:55};sub.name='Subtitle';sub.text=r.subtitle;sub.text.style={fontFamily:'DejaVu Sans',fontSize:r.slide===1?'22pt':'15pt',color:r.slide===1?'#E2EDF4':'#536879'};
 if(r.slide===1){text(s,'Cover credit','Ahmed Zakzouk\nBUAN 314–370\nDecember 7, 2026',75,530,1000,100,16,'#FFFFFF');}
 else if(r.figure){let bytes=await fs.readFile(root+'/output/review/figures/'+r.figure+'.png');s.images.add({blob:bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),contentType:'image/png',alt:r.title,fit:'contain',position:{left:68,top:205,width:1144,height:438}});}
 else if(r.slide===17){let values=[['Historical case','Age','Fee EURm','Prior min','Value EURm','Sporting prob.'],...summary.scenarios.map(x=>[x.case,String(x.age),String(x.fee_m),String(x.prior_minutes_k*1000),x.predicted_future_value_m.toFixed(2),(x.predicted_sporting_success*100).toFixed(1)+'%'])];const t=s.tables.add({rows:4,columns:6,left:66,top:245,width:1148,height:290,columnWidths:[275,90,145,155,210,273],values});t.borders.assign({style:'solid',fill:'#DCE5EB',width:1});for(let i=0;i<4;i++)for(let j=0;j<6;j++){let c=t.getCell(i,j);c.fill=i===0?'#174A6E':i%2?'#F1F5F7':'#FFFFFF';c.text.style={fontFamily:'DejaVu Sans',fontSize:'16pt',color:i===0?'#FFFFFF':'#172C3B',bold:i===0};}}
 else{r.points.forEach((p,i)=>{text(s,`Point ${i+1}`,p,82,235+i*112,1110,82,24,i===0?'#174A6E':'#172C3B',i===0)});}
 if(r.slide!==1)text(s,'Source footnote',r.figure?'Source: Transfermarkt-derived datasets; own analysis. See figure and notes.':r.slide===21?'Source: Project prompt log and recorded corrections. Reflection draft for review.':'Source: Project analysis and course instructions; see speaker notes.',64,670,1152,24,9,'#536879');
 const sources=['https://github.com/dcaribou/transfermarkt-datasets','https://github.com/d2ski/football-transfers-data',r.figure?`output/review/figures/${r.figure}.png and corresponding summary tables`:'output/review/summary.json; documentation/review_decisions.md'];
 s.speakerNotes.text=makeSpeakerNotesParagraphs({cues:[`Target ${r.seconds} seconds`,...r.cues,...(r.review_note?[r.review_note]:[])],sources});
}
await fs.mkdir(build+'/renders',{recursive:true});
for(let i=0;i<deck.slides.items.length;i++){let blob=await deck.export({slide:deck.slides.items[i],format:'png',scale:1});await fs.writeFile(build+`/renders/slide-${String(i+1).padStart(2,'0')}.png`,new Uint8Array(await blob.arrayBuffer()));}
const candidate=build+'/candidate.pptx';await(await PresentationFile.exportPptx(deck)).save(candidate);
const final=root+'/presentation/Football_Recruitment_Review_'+Date.now()+'.pptx';
await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath:final,pythonExecutable:process.env.CODEX_PRIMARY_RUNTIME_PYTHON,integrityValidatorPath:'/home/agent/.codex/skills/builtins/presentations/container_tools/inspect_presentation_package_integrity.py',layoutValidatorPath:'/home/agent/.codex/skills/builtins/presentations/container_tools/inspect_presentation_layout_geometry.py',requestedContentSlideCount:20,layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--require-native-table-slide','17'],requiredNativeTableOwnerSlides:[17],requiredNativeChartOwnerSlides:[],fontPolicy:{basis:'design',families:['DejaVu Sans']},verifyArtifactToolImport:true,receiptPath:build+'/validation.json'});
console.log('Saved validated editable presentation');
