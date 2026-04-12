<script>
	import { createEventDispatcher } from 'svelte';
	import { t } from '$lib/stores/locale.js';
	import { getPyodide } from '$lib/stores/pyodide.js';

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
		const pyodide = getPyodide();
		if (!pyodide) {
			status = 'PDF extraction requires the Python engine to be loaded. Please wait...';
			return '';
		}

		try {
			// Install pypdf if not already available
			try {
				pyodide.runPython("import pypdf");
			} catch {
				status = 'Installing PDF reader (one-time)...';
				await pyodide.loadPackage('micropip');
				const micropip = pyodide.pyimport('micropip');
				await micropip.install('pypdf');
			}

			const bytes = new Uint8Array(await file.arrayBuffer());
			pyodide.globals.set('_pdf_bytes', pyodide.toPy(bytes));
			const text = pyodide.runPython(`
import io
from pypdf import PdfReader

reader = PdfReader(io.BytesIO(bytes(_pdf_bytes)))
pages_text = []
for page in reader.pages:
    t = page.extract_text()
    if t:
        pages_text.append(t)

import re
result = ' '.join(pages_text)
result = re.sub(r'\\s+', ' ', result).strip()
result
`);
			pyodide.globals.delete('_pdf_bytes');
			return text || '';
		} catch (e) {
			console.error('PDF extraction error:', e);
			return '';
		}
	}
</script>

<div class="upload-zone" class:dragover role="region" aria-label={$t('upload.aria')} on:dragover={onDragOver} on:dragleave={onDragLeave} on:drop={onDrop}>
	<input bind:this={fileInput} type="file" accept={ACCEPTED} id="file-upload" class="sr-only" on:change={onFileSelect} aria-describedby="upload-status" />
	<p class="upload-prompt">{$t('upload.prompt')} <label for="file-upload" class="upload-link">{$t('upload.browse')}</label></p>
	<p class="upload-formats">{$t('upload.formats')}</p>
	{#if status}<p id="upload-status" class="upload-status" role="status" aria-live="polite">{status}</p>{/if}
</div>
