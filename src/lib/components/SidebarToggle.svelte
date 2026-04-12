<script>
	import { t } from '$lib/stores/locale.js';
	export let collapsed = false;
	function toggle() { collapsed = !collapsed; }
</script>

<button class="sidebar-toggle" type="button" aria-label={$t('sidebar.toggle')} aria-expanded={!collapsed} on:click={toggle}>
	{collapsed ? '\u2630' : '\u2715'}
</button>
