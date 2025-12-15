// Mobile nav toggle
function toggleMenu() {
    const menu = document.getElementById("mobileMenu");
    menu.classList.toggle("hidden");
}

// Dark mode toggle
function toggleDark() {
    document.body.classList.toggle("dark");
}

// Popup alerts
function popup(msg) {
    alert(msg);
}
