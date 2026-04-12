import{Z as e,nt as t}from"./ClSAPf6j.js";import"./C8gXDUDg.js";t();var n=e(!1),r=e(null),i=e(`Initializing...`),a=null;function o(){return a}async function s(e=``){try{i.set(`Loading Python runtime (first visit may take a few seconds)...`),a=await window.loadPyodide(),i.set(`Loading analysis packages...`);let t=await(await fetch(`${e}/python_packages.zip`)).arrayBuffer();a.unpackArchive(t,`zip`,{extractDir:`/packages`}),a.runPython(`import sys; sys.path.insert(0, '/packages')`),i.set(`Verifying engine...`),a.runPython(`from trust_engine import TrustEngine`),a.runPython(`
import json

def _serialize_report(report):
    tr = {}
    for k, t in report.tool_results.items():
        tr[k] = {
            'key': t.key, 'label': t.label, 'category': t.category,
            'score': t.score, 'status': t.status, 'summary': t.summary,
            'processing_time_ms': t.processing_time_ms,
            'errors': list(t.errors),
            'interpretation': list(t.interpretation),
            'recommendation': t.recommendation,
        }
    return json.dumps({
        'composite_score': report.composite_score,
        'trust_label': report.trust_label,
        'trust_description': report.trust_description,
        'trust_color': report.trust_color,
        'tool_results': tr,
        'category_scores': dict(report.category_scores),
        'text_metadata': dict(report.text_metadata),
        'recommendations': list(report.recommendations),
        'issues_found': report.issues_found,
        'total_processing_ms': report.total_processing_ms,
        'tools_run': report.tools_run,
        'tools_succeeded': report.tools_succeeded,
    })
`),n.set(!0),i.set(`Ready`)}catch(e){r.set(e.message),i.set(`Failed to load: `+e.message)}}function c(e,t){if(!a)throw Error(`Pyodide not loaded`);let n=`
from trust_engine import TrustEngine
_engine = TrustEngine(enabled_tools=${JSON.stringify(t)})
_report = _engine.analyze(${JSON.stringify(e)})
_serialize_report(_report)
`,r=a.runPython(n);return JSON.parse(r)}function l(){return localStorage.getItem(`theme`)||(window.matchMedia(`(prefers-color-scheme: dark)`).matches?`dark`:`light`)}var u=e(l());function d(){u.update(e=>e===`dark`?`light`:`dark`)}u.subscribe(e=>{document.body.classList.toggle(`dark`,e===`dark`),localStorage.setItem(`theme`,e)});export{i as a,c,s as i,d as n,r as o,o as r,n as s,u as t};