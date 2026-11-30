let ready;
async function initialise() {
  importScripts("https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js");
  const py = await loadPyodide({indexURL:"https://cdn.jsdelivr.net/pyodide/v0.27.7/full/"});
  await py.loadPackage("sympy");
  const response = await fetch("engine.py");
  if (!response.ok) throw Error("Moteur Python introuvable.");
  await py.runPythonAsync("import types\nengine = types.ModuleType('engine')");
  py.globals.set("engine_source", await response.text());
  await py.runPythonAsync("exec(engine_source, engine.__dict__)\ndel engine_source\nnotebook_bindings = {}");
  const count = await py.runPythonAsync("engine.smoke_test()");
  postMessage({type:"ready",count,version:"2.0-alpha"});
  return py;
}
ready = initialise();
ready.catch(error => postMessage({type:"fatal",error:String(error)}));
onmessage = async ({data}) => {
  try {
    const py = await ready;
    py.globals.set("user_expression", data.expression);
    py.globals.set("input_mode", data.mode || "auto");
    const output = await py.runPythonAsync(data.notebook ? "engine.notebook_json(user_expression, notebook_bindings)" : "engine.calculate_json(user_expression, input_mode)");
    postMessage({type:"result",id:data.id,result:JSON.parse(output)});
  } catch(error) {
    postMessage({type:"result",id:data.id,result:{error:String(error)}});
  }
};