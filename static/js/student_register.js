document.addEventListener("DOMContentLoaded", function () {

    // Password visibility toggle
    const passwordFields = document.querySelectorAll(
        'input[type="password"]'
    );

    passwordFields.forEach(function (input) {

        const toggle = document.createElement("button");

        toggle.type = "button";
        toggle.className = "password-toggle";
        toggle.innerHTML = '<i class="bi bi-eye"></i>';

        toggle.setAttribute("aria-label", "Show password");

        input.parentElement.appendChild(toggle);

        toggle.addEventListener("click", function () {

            if (input.type === "password") {

                input.type = "text";
                toggle.innerHTML = '<i class="bi bi-eye-slash"></i>';
                toggle.setAttribute("aria-label", "Hide password");

            } else {

                input.type = "password";
                toggle.innerHTML = '<i class="bi bi-eye"></i>';
                toggle.setAttribute("aria-label", "Show password");

            }

        });

    });


    // Password strength indicator
    const passwordInput = document.querySelector("#id_password1");

    if (passwordInput) {

        const strengthContainer = document.createElement("div");

        strengthContainer.innerHTML = `
            <div class="password-strength">
                <div class="password-strength-fill"></div>
            </div>
            <span class="password-strength-text">
                Password strength
            </span>
        `;

        passwordInput.parentElement.appendChild(strengthContainer);

        const strengthFill = strengthContainer.querySelector(
            ".password-strength-fill"
        );

        const strengthText = strengthContainer.querySelector(
            ".password-strength-text"
        );

        passwordInput.addEventListener("input", function () {

            const password = passwordInput.value;

            let score = 0;

            if (password.length >= 8) score++;
            if (/[A-Z]/.test(password)) score++;
            if (/[a-z]/.test(password)) score++;
            if (/[0-9]/.test(password)) score++;
            if (/[^A-Za-z0-9]/.test(password)) score++;

            const levels = [
                { width: "0%", text: "Password strength", color: "#e9edf4" },
                { width: "20%", text: "Very weak", color: "#dc5151" },
                { width: "40%", text: "Weak", color: "#e58b45" },
                { width: "60%", text: "Fair", color: "#e5b83f" },
                { width: "80%", text: "Good", color: "#5caa78" },
                { width: "100%", text: "Strong", color: "#21976a" }
            ];

            const level = levels[score];

            strengthFill.style.width = level.width;
            strengthFill.style.background = level.color;

            strengthText.textContent = level.text;

        });

    }


    // Prevent accidental multiple submissions
    const registrationForm = document.querySelector(".register-form");

    if (registrationForm) {

        registrationForm.addEventListener("submit", function () {

            const button = registrationForm.querySelector(
                ".register-button"
            );

            if (button) {

                button.disabled = true;
                button.innerHTML = `
                    Creating Account...
                    <i class="bi bi-arrow-repeat"></i>
                `;

            }

        });

    }

})