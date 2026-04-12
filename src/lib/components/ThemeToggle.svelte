<script>
	import { theme, toggleTheme } from '$lib/stores/theme.js';
	import { t } from '$lib/stores/locale.js';
</script>

<button class="theme-toggle" type="button" aria-label={$t('theme.aria')} on:click={toggleTheme}>
	<span aria-hidden="true">{$theme === 'dark' ? '\u2600' : '\u263E'}</span>
	<span>{$theme === 'dark' ? $t('theme.dark') : $t('theme.light')}</span>
</button>
