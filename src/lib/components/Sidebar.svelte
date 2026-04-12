<script>
	import { TOOL_REGISTRY } from '$lib/constants/toolRegistry.js';
	import ToolToggle from './ToolToggle.svelte';
	import ThemeToggle from './ThemeToggle.svelte';

	export let collapsed = false;
</script>

<aside class="sidebar" class:collapsed role="complementary" aria-label="Tool Configuration">
	<h2>AI Trust Dashboard</h2>
	<hr />
	<p>Analyze any AI-generated text across <strong>9 trust dimensions</strong> to understand how reliable, transparent, and trustworthy it is.</p>
	<hr />
	<h3 id="tools-heading">Tools</h3>
	<fieldset aria-labelledby="tools-heading" style="border:none;padding:0;margin:0;">
		<legend class="sr-only">Select analysis tools</legend>
		{#each Object.entries(TOOL_REGISTRY) as [key, meta]}
			<ToolToggle toolKey={key} icon={meta.icon} label={meta.short} />
		{/each}
	</fieldset>
	<hr />
	<h3>Theme</h3>
	<ThemeToggle />
	<hr />
	<section aria-label="About">
		<h3>About</h3>
		<p>Built for <strong>vibeFORWARD</strong> hackathon</p>
		<p><strong>Track 1</strong>: Trust & Transparency</p>
		<p><em>Making AI outputs clearer, more transparent, and easier for users to understand.</em></p>
	</section>
</aside>
