
// ==============================
// SIDEBAR TOGGLE
// ==============================

const menuToggle = document.getElementById("menuToggle");
const sidebar = document.getElementById("sidebar");

menuToggle.addEventListener("click", function () {
    sidebar.classList.toggle("open");
});

// Close sidebar when clicking outside on mobile
document.addEventListener("click", function (event) {

    if (
        window.innerWidth <= 768 &&
        !sidebar.contains(event.target) &&
        !menuToggle.contains(event.target)
    ) {
        sidebar.classList.remove("open");
    }

});


// ==============================
// NAVIGATION
// ==============================

function showSection(sectionId) {

    // Hide all page sections
    const sections = document.querySelectorAll(".page-section");

    sections.forEach(function (section) {
        section.classList.add("hidden-section");
    });

    // Show selected section
    const selectedSection = document.getElementById(sectionId);

    if (selectedSection) {

        // For sections inside the dashboard, show dashboard
        if (
            selectedSection.closest("#dashboard") &&
            sectionId !== "dashboard"
        ) {
            document.getElementById("dashboard")
                .classList.remove("hidden-section");

            selectedSection.scrollIntoView({
                behavior: "smooth",
                block: "start"
            });

        } else {
            selectedSection.classList.remove("hidden-section");
            window.scrollTo({
                top: 0,
                behavior: "smooth"
            });
        }
    }

    // Update active navigation link
    document.querySelectorAll(".menu-link").forEach(function (link) {
        link.classList.remove("active");
    });

    const activeLink = document.querySelector(
        '.menu-link[href="#' + sectionId + '"]'
    );

    if (activeLink) {
        activeLink.classList.add("active");
    }

    // Close sidebar on mobile
    sidebar.classList.remove("open");
}


// Attach navigation events
document.querySelectorAll(".menu-link").forEach(function (link) {

    link.addEventListener("click", function (event) {

        const sectionId = link.getAttribute("href").substring(1);

        if (sectionId === "logout") {
            return;
        }

        event.preventDefault();

        showSection(sectionId);

    });

});


// ==============================
// STUDENT SEARCH
// ==============================

const searchInput = document.getElementById("searchInput");

searchInput.addEventListener("input", function () {

    const searchValue = searchInput.value.toLowerCase();

    const rows = document.querySelectorAll("#studentTable tr");

    rows.forEach(function (row) {

        const studentData = row.innerText.toLowerCase();

        if (studentData.includes(searchValue)) {
            row.style.display = "";
        } else {
            row.style.display = "none";
        }

    });

});


// ==============================
// GATE PASS APPROVAL
// DEMO ONLY
// ==============================

function approveRequest(button) {

    const confirmation = confirm(
        "Are you sure you want to approve this gate pass?"
    );

    if (confirmation) {

        button.innerText = "Approved";
        button.classList.remove("btn-success");
        button.classList.add("btn-secondary");

        button.disabled = true;

        alert("Gate pass approved in this demo!");

    }

}


// ==============================
// LOGOUT
// DEMO ONLY
// ==============================

const logoutBtn = document.getElementById("logoutBtn");

logoutBtn.addEventListener("click", function (event) {

    event.preventDefault();

    const confirmation = confirm(
        "Are you sure you want to logout?"
    );

    if (confirmation) {
        alert("Demo logout. Connect Django authentication for real logout.");
    }

});


// ==============================
// INITIALIZE DASHBOARD
// ==============================

document.addEventListener("DOMContentLoaded", function () {

    showSection("dashboard");

    console.log("HostelHub Owner Dashboard Loaded Successfully!");

});
