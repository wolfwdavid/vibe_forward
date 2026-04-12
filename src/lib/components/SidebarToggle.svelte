<script>
	export let collapsed = false;

	function toggle() {
		collapsed = !collapsed;
	}
</script>

<button
	class="sidebar-toggle"
	type="button"
	aria-label="Toggle sidebar"
	aria-expanded={!collapsed}
	on:click={toggle}
>
	{collapsed ? '\u2630' : '\u2715'}
</button>
