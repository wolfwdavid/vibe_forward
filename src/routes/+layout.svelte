<script>
	import { onMount } from 'svelte';
	import { base } from '$app/paths';
	import { initPyodide } from '$lib/stores/pyodide.js';
	import { theme } from '$lib/stores/theme.js';
	import '../app.css';

	onMount(() => {
		// Apply theme class immediately
		document.body.classList.toggle('dark', $theme === 'dark');
		// Load Pyodide
		initPyodide(base);
	});
</script>

<slot />
