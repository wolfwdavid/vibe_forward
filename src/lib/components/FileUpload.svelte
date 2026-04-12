<script>
	import { createEventDispatcher } from 'svelte';

	const dispatch = createEventDispatcher();
	const ACCEPTED = '.txt,.md,.html,.htm,.pdf';

	let dragover = false;
	let fileName = '';
	let status = '';
	let fileInput;

	function onDragOver(e) {
		e.preventDefault();
		dragover = true;
	}

	function onDragLeave() {
		dragover = false;
	}

	function onDrop(e) {
		e.preventDefault();
		dragover = false;
		const file = e.dataTransfer?.files?.[0];
		if (file) processFile(file);
	}

	function onFileSelect(e) {
		const file = e.target.files?.[0];
		if (file) processFile(file);
	}

	async function processFile(file) {
		fileName = file.name;
		status = 'Reading...';
		const ext = file.name.split('.').pop().toLowerCase();

		try {
			let text = '';

			if (ext === 'txt' || ext === 'md') {
				text = await readAsText(file);
			} else if (ext === 'html' || ext === 'htm') {
				const raw = await readAsText(file);
				text = stripHtml(raw);
			} else if (ext === 'pdf') {
				text = await extractPdfText(file);
			} else {
				status = 'Unsupported file type. Use .txt, .md, .html, or .pdf';
				return;
			}

			text = text.trim();
			if (!text) {
				status = 'No text could be extracted from this file. Try pasting the text directly.';
				return;
			}

			status = `Loaded ${text.split(/\s+/).length} words from ${fileName}`;
			dispatch('extracted', { text, fileName });
		} catch (err) {
			status = 'Error reading file: ' + err.message;
		}
	}

	function readAsText(file) {
		return new Promise((resolve, reject) => {
			const reader = new FileReader();
			reader.onload = () => resolve(reader.result);
			reader.onerror = () => reject(reader.error);
			reader.readAsText(file);
		});
	}

	function stripHtml(html) {
		const doc = new DOMParser().parseFromString(html, 'text/html');
		// Remove script and style elements
		doc.querySelectorAll('script, style, nav, footer, header').forEach(el => el.remove());
		// Get article or body text
		const article = doc.querySelector('article') || doc.querySelector('main') || doc.body;
		return article?.textContent?.replace(/\s+/g, ' ') || '';
	}

	async function extractPdfText(file) {
		const bytes = await file.arrayBuffer();
		const uint8 = new Uint8Array(bytes);

		// Decode the raw PDF bytes to find text streams
		let raw = '';
		for (let i = 0; i < uint8.length; i++) {
			raw += String.fromCharCode(uint8[i]);
		}

		// Extract text between BT (begin text) and ET (end text) operators
		const textChunks = [];
		const btPattern = /BT\s([\s\S]*?)ET/g;
		let match;
		while ((match = btPattern.exec(raw)) !== null) {
			const block = match[1];
			// Extract text from Tj, TJ, and ' operators
			const tjMatches = block.match(/\(([^)]*)\)\s*Tj/g) || [];
			for (const tj of tjMatches) {
				const inner = tj.match(/\(([^)]*)\)/);
				if (inner) textChunks.push(inner[1]);
			}
			// TJ arrays: [(text) kerning (text) ...]
			const tjArrays = block.match(/\[(.*?)\]\s*TJ/g) || [];
			for (const tja of tjArrays) {
				const parts = tja.match(/\(([^)]*)\)/g) || [];
				for (const p of parts) {
					const inner = p.match(/\(([^)]*)\)/);
					if (inner) textChunks.push(inner[1]);
				}
			}
		}

		let text = textChunks.join(' ')
			.replace(/\\n/g, '\n')
			.replace(/\\r/g, '')
			.replace(/\\t/g, ' ')
			.replace(/\\\(/g, '(')
			.replace(/\\\)/g, ')')
			.replace(/\s+/g, ' ');

		// If BT/ET extraction failed, try to find readable ASCII runs
		if (!text.trim()) {
			const asciiRuns = raw.match(/[\x20-\x7E]{20,}/g) || [];
			text = asciiRuns
				.filter(r => !r.includes('/') && !r.includes('<<') && !r.includes('stream'))
				.join(' ')
				.replace(/\s+/g, ' ');
		}

		return text;
	}
</script>

<div
	class="upload-zone"
	class:dragover
	role="region"
	aria-label="File upload area"
	on:dragover={onDragOver}
	on:dragleave={onDragLeave}
	on:drop={onDrop}
>
	<input
		bind:this={fileInput}
		type="file"
		accept={ACCEPTED}
		id="file-upload"
		class="sr-only"
		on:change={onFileSelect}
		aria-describedby="upload-status"
	/>
	<p class="upload-prompt">
		Drag & drop a news article here, or
		<label for="file-upload" class="upload-link">browse files</label>
	</p>
	<p class="upload-formats">Supports: TXT, MD, HTML, PDF</p>
	{#if status}
		<p id="upload-status" class="upload-status" role="status" aria-live="polite">{status}</p>
	{/if}
</div>
