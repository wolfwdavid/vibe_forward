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
		// Try Pyodide-based extraction first (handles compressed streams)
		const pyodide = getPyodide();
		if (pyodide) {
			try {
				const bytes = new Uint8Array(await file.arrayBuffer());
				pyodide.globals.set('_pdf_bytes', pyodide.toPy(bytes));
				const text = pyodide.runPython(`
import io, re

data = bytes(_pdf_bytes)

# Decompress any FlateDecode streams and extract text
import zlib

text_parts = []

# Find all stream objects and decompress them
stream_pattern = rb'stream\\r?\\n(.+?)\\r?\\nendstream'
for match in re.finditer(stream_pattern, data, re.DOTALL):
    raw = match.group(1)
    # Try zlib decompression (FlateDecode - most common in modern PDFs)
    for start in range(min(10, len(raw))):
        try:
            decompressed = zlib.decompress(raw[start:])
            # Extract text operators from decompressed stream
            decoded = decompressed.decode('latin-1', errors='ignore')
            # BT...ET blocks
            for bt_match in re.finditer(r'BT(.+?)ET', decoded, re.DOTALL):
                block = bt_match.group(1)
                # Tj operator: (text) Tj
                for tj in re.findall(r'\\(([^)]*)\\)\\s*Tj', block):
                    text_parts.append(tj)
                # TJ operator: [(text) kern (text)] TJ
                for tja in re.findall(r'\\[([^\\]]*)\\]\\s*TJ', block):
                    for piece in re.findall(r'\\(([^)]*)\\)', tja):
                        text_parts.append(piece)
            break
        except Exception:
            continue

# Also try uncompressed BT/ET blocks in raw data
raw_text = data.decode('latin-1', errors='ignore')
for bt_match in re.finditer(r'BT(.+?)ET', raw_text, re.DOTALL):
    block = bt_match.group(1)
    for tj in re.findall(r'\\(([^)]*)\\)\\s*Tj', block):
        if tj not in text_parts:
            text_parts.append(tj)
    for tja in re.findall(r'\\[([^\\]]*)\\]\\s*TJ', block):
        for piece in re.findall(r'\\(([^)]*)\\)', tja):
            if piece not in text_parts:
                text_parts.append(piece)

result = ' '.join(text_parts)
# Clean up PDF escape sequences
result = result.replace('\\\\n', ' ').replace('\\\\r', '').replace('\\\\t', ' ')
result = re.sub(r'\\s+', ' ', result).strip()
result
`);
				pyodide.globals.delete('_pdf_bytes');
				if (text && text.length > 20) return text;
			} catch (e) {
				console.warn('Pyodide PDF extraction failed, trying JS fallback:', e);
			}
		}

		// JS fallback for simple uncompressed PDFs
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
		return textChunks.join(' ').replace(/\\n/g, ' ').replace(/\s+/g, ' ');
	}
</script>

<div class="upload-zone" class:dragover role="region" aria-label={$t('upload.aria')} on:dragover={onDragOver} on:dragleave={onDragLeave} on:drop={onDrop}>
	<input bind:this={fileInput} type="file" accept={ACCEPTED} id="file-upload" class="sr-only" on:change={onFileSelect} aria-describedby="upload-status" />
	<p class="upload-prompt">{$t('upload.prompt')} <label for="file-upload" class="upload-link">{$t('upload.browse')}</label></p>
	<p class="upload-formats">{$t('upload.formats')}</p>
	{#if status}<p id="upload-status" class="upload-status" role="status" aria-live="polite">{status}</p>{/if}
</div>
