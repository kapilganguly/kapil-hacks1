// Wait for the document to be fully loaded
document.addEventListener("DOMContentLoaded", () => {
    const loginForm = document.getElementById("login-form");
    const alertPlaceholder = document.getElementById("alert-placeholder");

    loginForm.addEventListener("submit", async (e) => {
        // Stop the form from submitting normally (which reloads the page) [27]
        e.preventDefault();

        const ambulanceNo = document.getElementById("ambulance-no").value;
        const password = document.getElementById("password").value;
        alertPlaceholder.textContent = ""; // Clear old errors

        const data = {
            ambulance_no: ambulanceNo,
            password: password
        };

        try {
            const response = await fetch('/api/login', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data) // [20]
            });

            const result = await response.json();

            if (response.ok) {
                // SUCCESS!
                // This implements the "pop with transition" request.
                
                // 1. Add a CSS class to start the fade-out animation [1, 2]
                document.body.classList.add('fade-out');
                
                // 2. Wait for the animation (500ms) to finish,
                //    then redirect to the ticket page [28]
                setTimeout(() => {
                    window.location.href = '/ticket'; // [25]
                }, 500);
                
            } else {
                // Show the error message from the API
                alertPlaceholder.textContent = result.error |

| "Login failed.";
            }

        } catch (error) {
            console.error("Login error:", error);
            alertPlaceholder.textContent = "Cannot connect to server.";
        }
    });
});