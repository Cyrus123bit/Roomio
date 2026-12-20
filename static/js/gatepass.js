document.addEventListener("DOMContentLoaded", function () {

    // ==========================================
    // 1. GATE PASS APPLICATION FORM
    // ==========================================

    const form = document.querySelector("#gatepass-form");

    if (form) {

        const departureInput = document.querySelector("#id_departure_datetime");
        const returnInput = document.querySelector("#id_expected_return_datetime");
        const purposeInput = document.querySelector("#id_purpose");
        const submitButton = form.querySelector(".submit-btn");

        // Set minimum departure date and time
        function setMinimumDeparture() {

            if (!departureInput) return;

            const now = new Date();
            now.setMinutes(now.getMinutes() - now.getTimezoneOffset());

            departureInput.min = now.toISOString().slice(0, 16);
        }

        setMinimumDeparture();

        // ==========================================
        // 2. DATE AND TIME VALIDATION
        // ==========================================

        function validateDates() {

            if (!departureInput || !returnInput) return true;

            const departure = new Date(departureInput.value);
            const returnDate = new Date(returnInput.value);
            const now = new Date();

            if (departureInput.value && departure <= now) {

                departureInput.setCustomValidity(
                    "Departure date and time must be in the future."
                );

                departureInput.reportValidity();
                return false;
            }

            departureInput.setCustomValidity("");

            if (
                departureInput.value &&
                returnInput.value &&
                returnDate <= departure
            ) {

                returnInput.setCustomValidity(
                    "Return date and time must be after departure."
                );

                returnInput.reportValidity();
                return false;
            }

            returnInput.setCustomValidity("");

            return true;
        }

        if (departureInput && returnInput) {

            departureInput.addEventListener("change", function () {

                returnInput.min = departureInput.value;

                validateDates();

            });

            returnInput.addEventListener("change", validateDates);

        }

        // ==========================================
        // 3. PURPOSE CHARACTER COUNTER
        // ==========================================

        if (purposeInput) {

            const counter = document.createElement("small");

            counter.className = "character-counter";

            purposeInput.insertAdjacentElement("afterend", counter);

            function updateCounter() {

                const length = purposeInput.value.length;

                counter.textContent = length + " characters";

            }

            purposeInput.addEventListener("input", updateCounter);

            updateCounter();

        }

        // ==========================================
        // 4. SUBMISSION CONFIRMATION
        // ==========================================

        form.addEventListener("submit", function (event) {

            if (!validateDates()) {

                event.preventDefault();
                return;

            }

            const confirmed = window.confirm(
                "Are you sure you want to submit your Gate Pass request?"
            );

            if (!confirmed) {

                event.preventDefault();
                return;

            }

            if (submitButton) {

                submitButton.disabled = true;

                submitButton.textContent = "Submitting...";

            }

        });

    }


    // ==========================================
    // 5. MY GATE PASSES SEARCH
    // ==========================================

    const searchInput = document.querySelector("#gatepass-search");

    const gatepassCards = document.querySelectorAll(".gatepass-card");


    // ==========================================
    // 6. STATUS FILTER
    // ==========================================

    const statusFilter = document.querySelector("#gatepass-status-filter");

    const noResults = document.querySelector("#no-filter-results");


    function filterGatepasses() {

        const searchText = searchInput
            ? searchInput.value.toLowerCase().trim()
            : "";

        const selectedStatus = statusFilter
            ? statusFilter.value.toLowerCase()
            : "all";

        let visibleCount = 0;

        gatepassCards.forEach(function (card) {

            const cardText = card.textContent.toLowerCase();

            const cardStatus = card.dataset.status
                ? card.dataset.status.toLowerCase()
                : "";

            const matchesSearch = cardText.includes(searchText);

            const matchesStatus =
                selectedStatus === "all" ||
                cardStatus === selectedStatus;

            if (matchesSearch && matchesStatus) {

                card.style.display = "";

                visibleCount++;

            } else {

                card.style.display = "none";

            }

        });


        // Show no matching results message

        if (noResults) {

            noResults.style.display =
                visibleCount === 0 && gatepassCards.length > 0
                    ? "block"
                    : "none";

        }

    }


    // Search event

    if (searchInput) {

        searchInput.addEventListener("input", filterGatepasses);

    }


    // Status filter event

    if (statusFilter) {

        statusFilter.addEventListener("change", filterGatepasses);

    }


    // ==========================================
    // 7. CLEAR SEARCH USING ESCAPE
    // ==========================================

    if (searchInput) {

        searchInput.addEventListener("keydown", function (event) {

            if (event.key === "Escape") {

                searchInput.value = "";

                filterGatepasses();

            }

        });

    }


    // ==========================================
    // 8. AUTO-HIDE NOTIFICATION MESSAGES
    // ==========================================

    const messages = document.querySelectorAll(".message");

    messages.forEach(function (message) {

        setTimeout(function () {

            message.style.transition = "opacity 0.5s ease";

            message.style.opacity = "0";

            setTimeout(function () {

                message.style.display = "none";

            }, 500);

        }, 5000);

    });


    // ==========================================
    // 9. INITIALIZE FILTERS
    // ==========================================

    if (gatepassCards.length > 0) {

        filterGatepasses();

    }

});