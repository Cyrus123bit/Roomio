document.addEventListener("DOMContentLoaded", function () {

    const sidebar = document.getElementById("sidebar");
    const menuToggle = document.getElementById("menuToggle");

    // Mobile sidebar toggle
    if (menuToggle && sidebar) {

        menuToggle.addEventListener("click", function (event) {
            event.stopPropagation();
            sidebar.classList.toggle("open");
        });

        // Close sidebar when clicking outside
        document.addEventListener("click", function (event) {

            if (
                sidebar.classList.contains("open") &&
                !sidebar.contains(event.target) &&
                !menuToggle.contains(event.target)
            ) {
                sidebar.classList.remove("open");
            }

        });

    }

    // Active sidebar navigation
    const navLinks = document.querySelectorAll(".nav-link");

    navLinks.forEach(function (link) {

        link.addEventListener("click", function () {

            navLinks.forEach(function (item) {
                item.classList.remove("active");
            });

            this.classList.add("active");

            // Close mobile sidebar after selection
            if (window.innerWidth <= 850 && sidebar) {
                sidebar.classList.remove("open");
            }

        });

    });

});