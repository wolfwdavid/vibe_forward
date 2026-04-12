<script>
	import { TOOL_REGISTRY } from '$lib/constants/toolRegistry.js';
	import { t } from '$lib/stores/locale.js';
	import ToolToggle from './ToolToggle.svelte';
	import ThemeToggle from './ThemeToggle.svelte';
	import LanguageSelector from './LanguageSelector.svelte';

	export let collapsed = false;
</script>

<aside class="sidebar" class:collapsed aria-label={$t('sidebar.tools.config')}>
	<h2>{$t('sidebar.title')}</h2>
	<hr />
	<p>{@html $t('sidebar.description')}</p>
	<hr />
	<h3 id="tools-heading">{$t('sidebar.tools')}</h3>
	<fieldset aria-labelledby="tools-heading" style="border:none;padding:0;margin:0;">
		<legend class="sr-only">{$t('sidebar.tools.legend')}</legend>
		{#each Object.entries(TOOL_REGISTRY) as [key, meta]}
			<ToolToggle toolKey={key} icon={meta.icon} label={$t(`tool.${key}.short`)} />
		{/each}
	</fieldset>
	<hr />
	<LanguageSelector />
	<hr />
	<h3>{$t('sidebar.theme')}</h3>
	<ThemeToggle />
	<hr />
	<section aria-label={$t('sidebar.about')}>
		<h3>{$t('sidebar.about')}</h3>
		<p>{@html $t('sidebar.about.built')}</p>
		<p>{@html $t('sidebar.about.track')}</p>
		<p><em>{$t('sidebar.about.mission')}</em></p>
	</section>
</aside>
