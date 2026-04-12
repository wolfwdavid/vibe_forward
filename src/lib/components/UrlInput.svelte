<script>
	import { createEventDispatcher } from 'svelte';
	import { t } from '$lib/stores/locale.js';

	const dispatch = createEventDispatcher();
	let url = '';
	let loading = false;
	let status = '';

	function isValidUrl(u) {
		try {
			const parsed = new URL(u);
			return parsed.protocol === 'http:' || parsed.protocol === 'https:';
		} catch {
			return false;
		}
	}

	async function onFetch() {
		status = '';
		const trimmed = url.trim();
		if (!trimmed) { status = $t('url.error.empty'); return; }
		if (!isValidUrl(trimmed)) { status = $t('url.error.invalid'); return; }

		loading = true;
		status = $t('url.fetching');

		try {
			// Try Jina AI Reader first — returns clean article text, CORS-enabled
			const jinaUrl = `https://r.jina.ai/${trimmed}`;
			let resp = await fetch(jinaUrl, {
				headers: { 'Accept': 'text/plain', 'X-Return-Format': 'text' }
			});

			if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
			let text = await resp.text();

			// Jina returns markdown-ish text; strip extra whitespace
			text = text.replace(/\s+/g, ' ').trim();

			if (!text || text.length < 50) {
				status = $t('url.error.empty_article');
				loading = false;
				return;
			}

			status = `${text.split(/\s+/).length} words fetched from ${new URL(trimmed).hostname}`;
			dispatch('extracted', { text, url: trimmed });
		} catch (err) {
			// Fallback: try allorigins proxy
			try {
				status = $t('url.fetching');
				const proxyUrl = `https://api.allorigins.win/get?url=${encodeURIComponent(url.trim())}`;
				const resp = await fetch(proxyUrl);
				const data = await resp.json();
				const doc = new DOMParser().parseFromString(data.contents, 'text/html');
				doc.querySelectorAll('script, style, nav, footer, header, aside').forEach(el => el.remove());
				const article = doc.querySelector('article') || doc.querySelector('main') || doc.body;
				const text = (article?.textContent || '').replace(/\s+/g, ' ').trim();
				if (!text || text.length < 50) {
					status = $t('url.error.empty_article');
					loading = false;
					return;
				}
				status = `${text.split(/\s+/).length} words fetched from ${new URL(url.trim()).hostname}`;
				dispatch('extracted', { text, url: url.trim() });
			} catch (err2) {
				status = $t('url.error.fetch') + (err.message || err2.message);
			}
		}
		loading = false;
	}

	function onKeydown(e) {
		if (e.key === 'Enter') { e.preventDefault(); onFetch(); }
	}
</script>

<div class="url-input">
	<label for="url-field">{$t('url.label')}</label>
	<div class="url-row">
		<input
			id="url-field"
			type="url"
			inputmode="url"
			placeholder="https://example.com/article"
			bind:value={url}
			on:keydown={onKeydown}
			disabled={loading}
		/>
		<button type="button" class="url-btn" on:click={onFetch} disabled={loading}>
			{loading ? $t('url.fetching') : $t('url.fetch')}
		</button>
	</div>
	{#if status}
		<p class="url-status" role="status" aria-live="polite">{status}</p>
	{/if}
</div>
