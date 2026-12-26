/* Load a pinned browser CPython runtime on demand; terminate the worker to stop execution. */
const BASE="https://cdn.jsdelivr.net/pyodide/v0.27.7/full/";
self.onmessage=async ({data})=>{
 try{
  self.postMessage({status:"Loading Python runtime…"});
  importScripts(BASE+"pyodide.js");
  const py=await loadPyodide({indexURL:BASE});
  const engineResponse=await fetch(new URL("engine.py",self.location.href));
  if(!engineResponse.ok)throw Error("Could not load the Python engine");
  await py.runPythonAsync(await engineResponse.text());
  if(data.mode!=="explain"){
   self.postMessage({status:"Preparing packages…"});
   await py.loadPackagesFromImports(data.source);
  }
  self.postMessage({status:"Running Python…",running:true});
  for(const key of ["source","stdin","mode","lang"])py.globals.set("_request_"+key,data[key]);
  const result=await py.runPythonAsync("json.dumps(execute(_request_source, _request_stdin, _request_mode, _request_lang), ensure_ascii=False)");
  self.postMessage({result:JSON.parse(result)});
 }catch(e){
  self.postMessage({failure:String(e.message||e)});
 }
};
