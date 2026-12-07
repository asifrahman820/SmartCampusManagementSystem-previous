// Main application JavaScript

/* =========================================
   SMART CAMPUS MANAGEMENT SYSTEM
   MAIN JAVASCRIPT
========================================= */

document.addEventListener("DOMContentLoaded", function () {

    // 1. Automatically hide notification messages
    const alerts = document.querySelectorAll(".alert");

    alerts.forEach(function (alert) {

        setTimeout(function () {
            alert.style.transition = "opacity 0.5s ease";
            alert.style.opacity = "0";

            setTimeout(function () {
                alert.remove();
            }, 500);

        }, 4000);

    });


    // 2. Confirmation before deleting records
    const deleteForms = document.querySelectorAll(
        'form[onsubmit*="confirm"]'
    );

    deleteForms.forEach(function (form) {

        form.addEventListener("submit", function (event) {

            const confirmed = confirm(
                "Are you sure you want to delete this record?"
            );

            if (!confirmed) {
                event.preventDefault();
            }

        });

    });


    // 3. Set minimum date for future booking and event forms
    const today = new Date();

    const year = today.getFullYear();
    const month = String(today.getMonth() + 1).padStart(2, "0");
    const day = String(today.getDate()).padStart(2, "0");

    const currentDate = `${year}-${month}-${day}`;

    const futureDateInputs = document.querySelectorAll(
        'input[name="booking_date"], input[name="event_date"]'
    );

    futureDateInputs.forEach(function (input) {
        input.min = currentDate;
    });


    // 4. Validate booking time
    const bookingForms = document.querySelectorAll(
        'form[action*="bookings/add"]'
    );

    bookingForms.forEach(function (form) {

        form.addEventListener("submit", function (event) {

            const start = form.querySelector(
                'input[name="start_time"]'
            );

            const end = form.querySelector(
                'input[name="end_time"]'
            );

            if (start && end && start.value && end.value) {

                if (end.value <= start.value) {
                    event.preventDefault();

                    alert(
                        "End time must be later than start time."
                    );
                }

            }

        });

    });


    // 5. Validate timetable time
    const timetableForms = document.querySelectorAll(
        'form[action*="timetable/add"]'
    );

    timetableForms.forEach(function (form) {

        form.addEventListener("submit", function (event) {

            const start = form.querySelector(
                'input[name="start_time"]'
            );

            const end = form.querySelector(
                'input[name="end_time"]'
            );

            if (start && end && start.value && end.value) {

                if (end.value <= start.value) {
                    event.preventDefault();

                    alert(
                        "Class end time must be later than start time."
                    );
                }

            }

        });

    });


    // 6. Password length validation
    const registrationForms = document.querySelectorAll(
        'form[action*="register"]'
    );

    registrationForms.forEach(function (form) {

        form.addEventListener("submit", function (event) {

            const password = form.querySelector(
                'input[name="password"]'
            );

            if (password && password.value.length < 8) {

                event.preventDefault();

                alert(
                    "Password must contain at least 8 characters."
                );

                password.focus();
            }

        });

    });


    // 7. Prevent multiple form submissions
    const forms = document.querySelectorAll("form");

    forms.forEach(function (form) {

        form.addEventListener("submit", function () {

            if (form.checkValidity()) {

                const submitButton = form.querySelector(
                    'button[type="submit"]'
                );

                if (submitButton) {
                    submitButton.disabled = true;
                    submitButton.textContent = "Processing...";
                }

            }

        });

    });


    // 8. Highlight the current navigation page
    const currentPath = window.location.pathname;

    const navigationLinks = document.querySelectorAll(
        ".main-header nav a"
    );

    navigationLinks.forEach(function (link) {

        const linkPath = new URL(
            link.href,
            window.location.origin
        ).pathname;

        if (linkPath === currentPath) {

            link.classList.add("active");

        }

    });


    // 9. Confirm logout
    const logoutLinks = document.querySelectorAll(
        'a[href*="/logout"]'
    );

    logoutLinks.forEach(function (link) {

        link.addEventListener("click", function (event) {

            const confirmed = confirm(
                "Are you sure you want to log out?"
            );

            if (!confirmed) {
                event.preventDefault();
            }

        });

    });


    console.log(
        "Smart Campus Management System loaded successfully."
    );

});
