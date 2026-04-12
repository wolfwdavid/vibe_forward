<script>
	import { EXAMPLES } from '$lib/constants/toolRegistry.js';
	import { pyodideReady } from '$lib/stores/pyodide.js';
	import { enabledToolList, enabledToolCount } from '$lib/stores/tools.js';
	import { analysisState, runAnalysis } from '$lib/stores/analysis.js';
	import FileUpload from './FileUpload.svelte';

	let text = '';
	let warning = '';

	function onExampleChange(e) {
		text = EXAMPLES[e.target.value] || '';
	}

	function onFileExtracted(e) {
		text = e.detail.text;
	}

	async function onAnalyze() {
		warning = '';
		if (!text.trim()) { warning = 'Please enter some text to analyze.'; return; }
		if ($enabledToolCount === 0) { warning = 'Enable at least one tool in the sidebar.'; return; }
		await runAnalysis(text, $enabledToolList);
	}
</script>

<div class="input-section">
	<label for="example-select">Load an example</label>
	<select id="example-select" on:change={onExampleChange}>
		<option value="">Select an example...</option>
		{#each Object.keys(EXAMPLES) as name}
			<option value={name}>{name}</option>
		{/each}
	</select>

	<FileUpload on:extracted={onFileExtracted} />

	<div class="input-divider" role="separator"><span>or paste text directly</span></div>

	<label for="text-input">AI-generated text to analyze</label>
	<textarea id="text-input" rows="6" placeholder="Paste any AI-generated text here..." bind:value={text}></textarea>

	<div class="action-row">
		<button
			class="primary-btn"
			type="button"
			disabled={!$pyodideReady || $analysisState === 'loading'}
			on:click={onAnalyze}
		>
			Analyze Trust
		</button>
		<span class="caption">{$enabledToolCount} of 9 tools enabled</span>
	</div>

	{#if warning}
		<div class="warning-msg" role="alert">{warning}</div>
	{/if}
</div>
