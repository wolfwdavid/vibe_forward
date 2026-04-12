import { writable } from 'svelte/store';
import { browser } from '$app/environment';

function getInitialTheme() {
	if (!browser) return 'light';
	const saved = localStorage.getItem('theme');
	if (saved) return saved;
	if (window.matchMedia('(prefers-color-scheme: dark)').matches) return 'dark';
	return 'light';
}

export const theme = writable(getInitialTheme());

export function toggleTheme() {
	theme.update(t => t === 'dark' ? 'light' : 'dark');
}

if (browser) {
	theme.subscribe(value => {
		document.body.classList.toggle('dark', value === 'dark');
		localStorage.setItem('theme', value);
	});
}
