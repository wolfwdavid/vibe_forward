<script>
	export let message = '';
</script>

{#if message}
	<div class="warning-msg" role="alert">{message}</div>
{/if}
