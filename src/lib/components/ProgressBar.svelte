<script>
	import { analysisState, progressPercent, progressText } from '$lib/stores/analysis.js';
</script>

{#if $analysisState === 'loading'}
	<div class="progress-section">
		<div class="progress-bar" role="progressbar" aria-valuenow={$progressPercent} aria-valuemin="0" aria-valuemax="100">
			<div class="progress-fill" style="width: {$progressPercent}%"></div>
		</div>
		<p class="progress-text">{$progressText}</p>
	</div>
{/if}
