import { writable, get } from 'svelte/store';

export const pyodideReady = writable(false);
export const pyodideError = writable(null);
export const loadingStatus = writable('Initializing...');

let pyodideInstance = null;

export function getPyodide() {
	return pyodideInstance;
}

export async function initPyodide(basePath = '') {
	try {
		loadingStatus.set('Loading Python runtime (first visit may take a few seconds)...');
		pyodideInstance = await window.loadPyodide();

		loadingStatus.set('Loading analysis packages...');
		const resp = await fetch(`${basePath}/python_packages.zip`);
		const buf = await resp.arrayBuffer();
		pyodideInstance.unpackArchive(buf, 'zip', { extractDir: '/packages' });
		pyodideInstance.runPython("import sys; sys.path.insert(0, '/packages')");

		loadingStatus.set('Verifying engine...');
		pyodideInstance.runPython("from trust_engine import TrustEngine");

		// Define serializer once
		pyodideInstance.runPython(`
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
`);

		pyodideReady.set(true);
		loadingStatus.set('Ready');
	} catch (e) {
		pyodideError.set(e.message);
		loadingStatus.set('Failed to load: ' + e.message);
	}
}

export function runPythonAnalysis(text, enabledToolKeys) {
	if (!pyodideInstance) throw new Error('Pyodide not loaded');
	const toolsJson = JSON.stringify(enabledToolKeys);
	const textEsc = JSON.stringify(text);
	const code = `
from trust_engine import TrustEngine
_engine = TrustEngine(enabled_tools=${toolsJson})
_report = _engine.analyze(${textEsc})
_serialize_report(_report)
`;
	const resultJson = pyodideInstance.runPython(code);
	return JSON.parse(resultJson);
}
