import { writable } from 'svelte/store';
import { runPythonAnalysis } from '$lib/stores/pyodide.js';

export const reportData = writable(null);
export const analysisState = writable('idle'); // idle | loading | success | error
export const analysisError = writable(null);
export const progressPercent = writable(0);
export const progressText = writable('');

export async function runAnalysis(text, enabledToolKeys) {
	analysisState.set('loading');
	analysisError.set(null);
	progressPercent.set(10);
	progressText.set('Running analysis...');

	try {
		progressPercent.set(30);
		const report = runPythonAnalysis(text, enabledToolKeys);
		progressPercent.set(80);
		progressText.set('Rendering results...');
		reportData.set(report);
		progressPercent.set(100);
		progressText.set('Analysis complete!');
		analysisState.set('success');
	} catch (e) {
		analysisError.set(e.message);
		analysisState.set('error');
		progressText.set('Error: ' + e.message);
	}
}
