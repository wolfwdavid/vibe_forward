export function handleTabKeyboard(event, tabs, onSwitch) {
	const idx = tabs.indexOf(event.target.dataset.key || event.target.id);
	if (idx < 0) return;
	let next = -1;
	if (event.key === 'ArrowRight' || event.key === 'ArrowDown') next = (idx + 1) % tabs.length;
	else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') next = (idx - 1 + tabs.length) % tabs.length;
	else if (event.key === 'Home') next = 0;
	else if (event.key === 'End') next = tabs.length - 1;
	if (next >= 0) {
		event.preventDefault();
		onSwitch(tabs[next]);
	}
}
