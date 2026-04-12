<script>
	import { createEventDispatcher } from 'svelte';
	import { t } from '$lib/stores/locale.js';

	const dispatch = createEventDispatcher();
	const ACCEPTED = '.txt,.md,.html,.htm,.pdf';

	let dragover = false;
	let fileName = '';
	let status = '';
	let fileInput;

	function onDragOver(e) { e.preventDefault(); dragover = true; }
	function onDragLeave() { dragover = false; }
	function onDrop(e) { e.preventDefault(); dragover = false; const file = e.dataTransfer?.files?.[0]; if (file) processFile(file); }
	function onFileSelect(e) { const file = e.target.files?.[0]; if (file) processFile(file); }

	async function processFile(file) {
		fileName = file.name;
		status = $t('upload.reading');
		const ext = file.name.split('.').pop().toLowerCase();
		try {
			let text = '';
			if (ext === 'txt' || ext === 'md') { text = await readAsText(file); }
			else if (ext === 'html' || ext === 'htm') { text = stripHtml(await readAsText(file)); }
			else if (ext === 'pdf') { text = await extractPdfText(file); }
			else { status = $t('upload.error.type'); return; }
			text = text.trim();
			if (!text) { status = $t('upload.error.empty'); return; }
			status = `${text.split(/\s+/).length} words — ${fileName}`;
			dispatch('extracted', { text, fileName });
		} catch (err) { status = $t('upload.error.read') + err.message; }
	}

	function readAsText(file) { return new Promise((res, rej) => { const r = new FileReader(); r.onload = () => res(r.result); r.onerror = () => rej(r.error); r.readAsText(file); }); }

	function stripHtml(html) {
		const doc = new DOMParser().parseFromString(html, 'text/html');
		doc.querySelectorAll('script, style, nav, footer, header').forEach(el => el.remove());
		const article = doc.querySelector('article') || doc.querySelector('main') || doc.body;
		return article?.textContent?.replace(/\s+/g, ' ') || '';
	}

	async function extractPdfText(file) {
		const bytes = await file.arrayBuffer();
		const uint8 = new Uint8Array(bytes);
		let raw = '';
		for (let i = 0; i < uint8.length; i++) raw += String.fromCharCode(uint8[i]);
		const textChunks = [];
		const btPattern = /BT\s([\s\S]*?)ET/g;
		let match;
		while ((match = btPattern.exec(raw)) !== null) {
			const block = match[1];
			const tjMatches = block.match(/\(([^)]*)\)\s*Tj/g) || [];
			for (const tj of tjMatches) { const inner = tj.match(/\(([^)]*)\)/); if (inner) textChunks.push(inner[1]); }
			const tjArrays = block.match(/\[(.*?)\]\s*TJ/g) || [];
			for (const tja of tjArrays) { const parts = tja.match(/\(([^)]*)\)/g) || []; for (const p of parts) { const inner = p.match(/\(([^)]*)\)/); if (inner) textChunks.push(inner[1]); } }
		}
		let text = textChunks.join(' ').replace(/\\n/g, '\n').replace(/\\r/g, '').replace(/\\\(/g, '(').replace(/\\\)/g, ')').replace(/\s+/g, ' ');
		if (!text.trim()) {
			const asciiRuns = raw.match(/[\x20-\x7E]{20,}/g) || [];
			text = asciiRuns.filter(r => !r.includes('/') && !r.includes('<<') && !r.includes('stream')).join(' ').replace(/\s+/g, ' ');
		}
		return text;
	}
</script>

<div class="upload-zone" class:dragover role="region" aria-label={$t('upload.aria')} on:dragover={onDragOver} on:dragleave={onDragLeave} on:drop={onDrop}>
	<input bind:this={fileInput} type="file" accept={ACCEPTED} id="file-upload" class="sr-only" on:change={onFileSelect} aria-describedby="upload-status" />
	<p class="upload-prompt">{$t('upload.prompt')} <label for="file-upload" class="upload-link">{$t('upload.browse')}</label></p>
	<p class="upload-formats">{$t('upload.formats')}</p>
	{#if status}<p id="upload-status" class="upload-status" role="status" aria-live="polite">{status}</p>{/if}
</div>
