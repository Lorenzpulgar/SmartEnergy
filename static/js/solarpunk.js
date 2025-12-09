// Dark/Light Mode Toggle logic
const toggleSwitch = document.querySelector('.theme-switch input[type="checkbox"]');
const body = document.querySelector('body');

function switchTheme(e) {
    if (e.target.checked) {
        body.classList.remove('day');
        body.classList.add('night');
        localStorage.setItem('theme', 'night');
    } else {
        body.classList.remove('night');
        body.classList.add('day');
        localStorage.setItem('theme', 'day');
    }
}

toggleSwitch.addEventListener('change', switchTheme, false);

// Check for saved user preference, if any, on load of the website
const currentTheme = localStorage.getItem('theme') ? localStorage.getItem('theme') : null;

if (currentTheme) {
    body.classList.remove('day', 'night');
    body.classList.add(currentTheme);

    if (currentTheme === 'night') {
        toggleSwitch.checked = true;
    }
}
