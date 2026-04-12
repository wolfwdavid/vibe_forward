<script>
	import { pyodideReady, loadingStatus, pyodideError } from '$lib/stores/pyodide.js';
</script>

{#if !$pyodideReady}
	<div class="loading-overlay" role="status" aria-live="polite">
		<div class="loading-spinner" aria-hidden="true"></div>
		<p>{$loadingStatus}</p>
		{#if $pyodideError}
			<p style="color: var(--color-critical); max-width: 600px; word-break: break-word;">{$pyodideError}</p>
		{/if}
	</div>
{/if}
