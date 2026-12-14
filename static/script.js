// AI Assistance:
// ChatGPT (OpenAI) helped explain JavaScript search functionality
// and troubleshoot implementation issues.

document.addEventListener("DOMContentLoaded", function () {

    function setupSearch(inputId, hiddenId, resultsId) {
        const input = document.getElementById(inputId);
        const hiddenInput = document.getElementById(hiddenId);
        const results = document.getElementById(resultsId);

        if (!input || !hiddenInput || !results) {
            return;
        }

        const options = Array.from(
            results.querySelectorAll(".search-result")
        );

        input.addEventListener("focus", function () {
            results.style.display = "block";
        });

        input.addEventListener("input", function () {
            const searchText = input.value.toLowerCase();

            // Clear the previous selection if the user edits the text.
            hiddenInput.value = "";

            options.forEach(function (option) {
                const label = option.dataset.label.toLowerCase();

                option.style.display = label.includes(searchText)
                    ? "block"
                    : "none";
            });

            results.style.display = "block";
        });

        options.forEach(function (option) {
            option.addEventListener("click", function () {
                input.value = option.dataset.label;
                hiddenInput.value = option.dataset.id;
                results.style.display = "none";
            });
        });

        document.addEventListener("click", function (event) {
            if (!input.contains(event.target) &&
                !results.contains(event.target)) {
                results.style.display = "none";
            }
        });
    }

    setupSearch("bookSearch", "bookId", "bookResults");
    setupSearch("memberSearch", "memberId", "memberResults");

    const form = document.getElementById("borrowForm");

    if (form) {
        form.addEventListener("submit", function (event) {
            const bookId = document.getElementById("bookId").value;
            const memberId = document.getElementById("memberId").value;

            if (!bookId || !memberId) {
                event.preventDefault();
                alert("Please select a book and a member from the search results.");
            }
        });
    }
});