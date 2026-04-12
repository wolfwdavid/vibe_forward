<script>
	import { EXAMPLES, getRandomExample } from '$lib/constants/toolRegistry.js';
	import { pyodideReady } from '$lib/stores/pyodide.js';
	import { enabledToolList, enabledToolCount } from '$lib/stores/tools.js';
	import { analysisState, runAnalysis } from '$lib/stores/analysis.js';
	import { t } from '$lib/stores/locale.js';
	import FileUpload from './FileUpload.svelte';

	let text = '';
	let warning = '';

	function onExampleChange(e) {
		const choice = e.target.value;
		if (choice) {
			text = getRandomExample(choice);
			// Reset so re-selecting the same option re-rolls a new variant
			e.target.value = '';
		} else {
			text = '';
		}
	}

	function onFileExtracted(e) {
		text = e.detail.text;
	}

	async function onAnalyze() {
		warning = '';
		if (!text.trim()) { warning = $t('input.warning.empty'); return; }
		if ($enabledToolCount === 0) { warning = $t('input.warning.notools'); return; }
		await runAnalysis(text, $enabledToolList);
	}
</script>

<div class="input-section">
	<label for="example-select">{$t('input.example.label')}</label>
	<select id="example-select" on:change={onExampleChange}>
		<option value="">{$t('input.example.default')}</option>
		{#each Object.keys(EXAMPLES) as name}
			<option value={name}>{$t(`example.${name === 'Well-sourced technical claim' ? 'wellsourced' : name === 'Vague unsourced claim' ? 'vague' : name === 'Hedged analysis with data' ? 'hedged' : 'short'}`)}</option>
		{/each}
	</select>

	<FileUpload on:extracted={onFileExtracted} />

	<div class="input-divider" role="separator"><span>{$t('input.divider')}</span></div>

	<label for="text-input">{$t('input.textarea.label')}</label>
	<textarea id="text-input" rows="6" placeholder={$t('input.textarea.placeholder')} bind:value={text}></textarea>

	<div class="action-row">
		<button class="primary-btn" type="button" disabled={!$pyodideReady || $analysisState === 'loading'} on:click={onAnalyze}>
			{$t('input.analyze')}
		</button>
		<span class="caption">{$enabledToolCount} {$t('input.tools.enabled')}</span>
	</div>

	{#if warning}
		<div class="warning-msg" role="alert">{warning}</div>
	{/if}
</div>
