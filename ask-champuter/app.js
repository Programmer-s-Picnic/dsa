"use strict";
const $=id=>document.getElementById(id);
const K=Knowledge;
let recent=null, challenge=null, worker=null, timer=null, busy=false;
const text=(en,hi)=>$("language").value==="hi"?hi:en;
function el(tag,content,cls){const node=document.createElement(tag);if(content!==undefined)node.textContent=content;if(cls)node.className=cls;return node;}
function button(label,action){const b=el("button",label);b.type="button";b.addEventListener("click",action);return b;}
function message(who,content){const m=el("div",undefined,"msg "+who);if(content)m.append(el("p",content));$("messages").append(m);scrollChat();return m;}
function scrollChat(){$("messages").scrollTop=$("messages").scrollHeight;}
function welcome(){message("bot",text("Hello! I am Champuter. Ask a Python question, choose a topic, paste a traceback, or try a coding exercise. I use a curated knowledge base and real Python execution.","Namaste! Main Champuter hoon. Python question poocho, topic choose karo, traceback paste karo ya coding exercise try karo. Main curated knowledge base aur real Python execution use karta hoon."));}
function reply(t,q,more=false){
 recent=t;
 const m=message("bot");
 m.append(el("h3",t.title));
 const goal=$("audience").value;
 if(goal==="exam")m.append(el("b",text("Definition and example","Definition aur example")));
 if(goal==="interview")m.append(el("b",text("Key concept to explain","Interview mein samjhane wala concept")));
 m.append(el("p",text(t.en,t.hi)));
 m.append(el("pre",t.code));
 if(goal==="interview"||more)m.append(el("p",text("Try explaining how the output is produced before you run the example.","Example run karne se pehle samjhao ki output kaise aayega.")));
 const a=el("div",undefined,"answer-actions");
 a.append(button(text("Open in editor","Editor mein kholo"),()=>loadExample(t)),button(text("Practice","Practice karo"),()=>startChallenge(t)),button(text("Dry run example","Example dry run"),()=>{if(busy)return;if(loadExample(t))execute("trace");}));
 m.append(a);
 const lesson=el("a",text("Related lesson →","Related lesson dekho →"),"lesson");lesson.href=t.url;m.append(lesson);scrollChat();
}
function ask(raw){
 const q=raw.trim();if(!q)return;
 message("user",q);
 const diagnostic=Object.keys(K.errors).find(e=>new RegExp("\\b"+e+"\\b","i").test(q));
 if(diagnostic){const m=message("bot");m.append(el("h3",diagnostic),el("p",K.errors[diagnostic][$("language").value==="hi"?1:0]));m.append(button(text("Debug my editor code","Editor code debug karo"),()=>execute("debug")));scrollChat();return;}
 // Pasted source is never executed automatically.
 const fenced=q.match(/\x60\x60\x60(?:python)?\s*\n([\s\S]*?)\x60\x60\x60/i);
 const code=fenced?.[1]||((/\n/.test(q)||/^\s*(?:print\s*\(|[a-zA-Z_]\w*\s*=)/.test(q))&&/(^|\n)\s*(?:def\s|class\s|for\s|while\s|if\s|import\s|from\s|print\s*\(|[a-zA-Z_]\w*\s*=)/.test(q)?q:null);
 if(code){const m=message("bot",text("I detected Python-like code. Load it into the workspace, then use Explain, Debug, or Run. I will not execute it automatically.","Python jaisa code mila. Workspace mein load karo, phir Explain, Debug ya Run use karo. Main ise automatically execute nahi karunga."));
 m.append(button(text("Load pasted code","Code load karo"),()=>setCode(code,"")));scrollChat();return;}
 const matches=K.match(q);
 const practice=/\b(practice|exercise|quiz|challenge|test me|question do|abhyas)\b/i.test(q);
 if(practice){startChallenge(matches[0]||recent||K.topics[1]);return;}
 const followup=/^(why|how|explain further|more|another example|example|show example|dry run|trace|samjhao|aur batao)(\s*[?.!])?$/i.test(q);
 if(followup&&recent){reply(recent,q,true);return;}
 if(/^(hi|hello|hey|namaste|good morning)[!. ]*$/i.test(q)){welcome();return;}
 if(matches.length){
  if(/\b(vs|versus|difference|compare|antar|farak)\b/i.test(q)&&matches.length>1){reply(matches[0],q);reply(matches[1],q);return;}
  reply(matches[0],q);return;
 }
 const m=message("bot",text("I don’t have a reliable curated answer for that question yet. Try a more specific Python topic, paste code into the editor, or ask about an error such as TypeError. You can also explore our complete Python lessons.","Is question ka reliable curated answer abhi mere paas nahi hai. Specific Python topic poocho, editor mein code paste karo, ya TypeError jaise error ke baare mein poocho. Hamare Python lessons bhi dekho."));
 const a=el("a","Explore Python course →","lesson");a.href="/python/";m.append(a);scrollChat();
}
function setCode(code,stdin){if(busy)return false;if($("code").value!==code&&$("code").value!==""){if(!confirm("Replace the current code in the workspace?"))return false;} $("code").value=code;$("stdin").value=stdin||"";$("output").textContent="Ready to run.";$("details").replaceChildren();return true;}
function loadExample(t){if(setCode(t.code,t.input)){closeChallenge();$("code").focus({preventScroll:false});return true;}return false;}
function closeChallenge(){challenge=null;$("challenge").hidden=true;$("check").hidden=true;}
function startChallenge(t){
 if(busy)return;
 if(!setCode("# Write your solution here\n",t.input))return;
 recent=t;challenge=t;const c=$("challenge");c.hidden=false;c.className="challenge";c.replaceChildren(el("b","Practice: "+t.title),el("p",t.exercise),el("p","Expected sample output: "+t.expected));
 if(t.input)c.append(el("p","Sample input: "+t.input));
 c.append(button("Show example solution",()=>{const m=message("bot",text("One possible solution:","Ek possible solution:"));m.append(el("pre",t.solution));scrollChat();}),button("End practice",closeChallenge));
 $("check").hidden=false;const m=message("bot",text("Try this exercise in the workspace. Use Check answer to compare your output with the sample. This checks the sample only, not every possible input or your algorithm.","Workspace mein exercise solve karo. Check answer sample output se compare karta hai. Yeh sirf sample check hai, har possible input ya algorithm ka proof nahi."));m.append(el("p",t.exercise));scrollChat();
}
function renderTopicList(){const search=$("topicSearch").value.toLowerCase().trim();$("topicList").replaceChildren(...K.topics.filter(t=>[t.title,...t.aliases].join(" ").toLowerCase().includes(search)).map(t=>{const b=button(t.title,()=>{message("user",t.title);reply(t,t.title);});b.className="topic";return b;}));}
function setBusy(on){busy=on;for(const id of ["run","trace","explain","debug","check"])$(id).disabled=on;$("stop").disabled=!on;}
function finish(status){if(timer)clearTimeout(timer);if(worker)worker.terminate();worker=null;timer=null;setBusy(false);$("status").textContent=status;}
function timeoutMessage(){finish("Stopped");$("output").textContent="Execution timed out. Check for an infinite loop or a network/package download problem.";}
function renderTable(headers,rows){const table=el("table"),head=el("thead"),tr=el("tr");for(const h of headers)tr.append(el("th",h));head.append(tr);table.append(head);const b=el("tbody");for(const row of rows){const r=el("tr");for(const v of row)r.append(el("td",String(v)));b.append(r);}table.append(b);return table;}
function execute(action){
 if(busy)return;
 const source=$("code").value.trimEnd();if(!source.trim()){ $("output").textContent="Enter Python code first.";return;}
 if(action==="check"&&!challenge)return;
 const currentChallenge=challenge;
 $("details").replaceChildren();$("output").textContent="Starting browser Python…";$("status").textContent="Loading";setBusy(true);
 const mode=action==="trace"?"trace":action==="explain"?"explain":"run";
 try{worker=new Worker("worker.js");}catch(e){finish("Unavailable");$("output").textContent="Could not start Python worker: "+e.message;return;}
 timer=setTimeout(timeoutMessage,90000);
 worker.onerror=e=>{finish("Unavailable");$("output").textContent="Could not load Python: "+e.message+"\nCheck your internet connection and try again.";};
 worker.onmessage=({data})=>{
  if(data.status){$("status").textContent=data.status;if(data.running){clearTimeout(timer);timer=setTimeout(timeoutMessage,10000);}return;}
  if(data.failure){finish("Unavailable");$("output").textContent="Python runtime/package could not load: "+data.failure;return;}
  if(!data.result)return;
  const r=data.result;finish(r.ok?"Complete":"Error");$("output").textContent=[r.output,r.error].filter(Boolean).join("\n")||(r.ok?(mode==="explain"?"Code parsed successfully.":"Program completed with no printed output."):"Unknown error");
  if(r.error){
   const name=Object.keys(K.errors).find(x=>r.error.includes(x));
   const advice=name?K.errors[name][$("language").value==="hi"?1:0]:text("Review the reported error and the indicated line.","Error aur dikhayi gayi line check karo.");
   $("details").append(el("h3","What went wrong?"),el("p",advice));
   if(action==="debug"){message("bot",r.error+"\n"+advice);scrollChat();}
  }else if(action==="debug"){message("bot",text("The program ran successfully with the supplied inputs. That does not prove its logic is correct; try a dry run or additional test cases.","Diye gaye inputs ke saath program successfully chala. Logic sahi hona prove nahi hua; dry run aur doosre test cases try karo."));}
  if(r.explanations.length){$("details").append(el("h3",text("Statement-by-statement explanation","Statement-by-statement explanation")),renderTable(["Line","Code","Meaning"],r.explanations.map(x=>[x.line,x.code,x.description])));}
  if(r.steps.length){$("details").append(el("h3","Execution trace"),el("p","Values are shown immediately before each line (or at function return). Collections show type and length."),renderTable(["Event","Line / scope","Variables"],r.steps.map(s=>[s.event,s.line+" / "+s.scope,Object.entries(s.values).map(([k,v])=>k+" = "+v).join("\n")||"—"])));}
  if(action==="check"&&currentChallenge){
   const ok=r.ok&&r.output.trim()===currentChallenge.expected.trim();
   const feedback=ok?text("Sample passed! Try changing inputs to check more cases.","Sample pass! Aur cases ke liye inputs badal kar dekho."):text("Sample did not match. Compare your actual output with the expected output:","Sample match nahi hua. Actual aur expected output compare karo:");
   const m=message("bot",feedback);if(!ok)m.append(el("pre",currentChallenge.expected));scrollChat();
  }
 };
 worker.postMessage({source,stdin:action==="check"?currentChallenge.input:$("stdin").value,mode,lang:$("language").value});
}
$("chatForm").addEventListener("submit",e=>{e.preventDefault();const q=$("question").value;$("question").value="";ask(q);});
$("question").addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.shiftKey&&!e.isComposing){e.preventDefault();$("chatForm").requestSubmit();}});
$("topicSearch").addEventListener("input",renderTopicList);
$("prompts").addEventListener("click",e=>{if(e.target.tagName==="BUTTON")ask(e.target.textContent);});
$("clear").addEventListener("click",()=>{$("messages").replaceChildren();recent=null;welcome();});
$("language").addEventListener("change",()=>message("bot",text("English selected. You can continue your conversation.","Hinglish selected. Aap conversation jaari rakh sakte hain.")));
for(const a of ["run","trace","explain","debug","check"])$(a).addEventListener("click",()=>execute(a));
$("stop").addEventListener("click",()=>{finish("Stopped");$("output").textContent="Execution stopped.";});
$("copyCode").addEventListener("click",async()=>{try{await navigator.clipboard.writeText($("code").value);$("copyCode").textContent="Copied";setTimeout(()=>$("copyCode").textContent="Copy",900);}catch{$("code").select();$("status").textContent="Select and copy code";}});
$("code").addEventListener("keydown",e=>{if(e.key==="Tab"&&!e.shiftKey){e.preventDefault();const a=e.target.selectionStart,b=e.target.selectionEnd;e.target.setRangeText("    ",a,b,"end");}});
function theme(v){document.documentElement.dataset.theme=v;$("theme").textContent=v==="dark"?"Light mode":"Dark mode";try{localStorage.setItem("ask-champuter-theme",v);}catch{}}
try{theme(localStorage.getItem("ask-champuter-theme")||"light");}catch{theme("light");}
$("theme").addEventListener("click",()=>theme(document.documentElement.dataset.theme==="dark"?"light":"dark"));
renderTopicList();welcome();
