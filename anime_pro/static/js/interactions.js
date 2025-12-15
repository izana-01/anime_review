// Like button visual effect
function animateLike(id) {
    let btn = document.getElementById("like_" + id);
    btn.classList.add("pop");
    setTimeout(() => btn.classList.remove("pop"), 300);
}

// Follow button fade
function animateFollow(id) {
    let btn = document.getElementById("follow_" + id);
    btn.classList.add("fade-in");
}

// Smooth scroll to comments
function scrollToComments() {
    document.getElementById("commentsSection").scrollIntoView({ behavior: "smooth" });
}
