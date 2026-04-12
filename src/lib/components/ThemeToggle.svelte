<script>
	import { theme, toggleTheme } from '$lib/stores/theme.js';
</script>

<button class="theme-toggle" type="button" aria-label="Switch between light and dark mode" on:click={toggleTheme}>
	<span aria-hidden="true">{$theme === 'dark' ? '\u2600' : '\u263E'}</span>
	<span>{$theme === 'dark' ? 'Light mode' : 'Dark mode'}</span>
</button>
