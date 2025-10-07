document.addEventListener('DOMContentLoaded', () => {
    const leaveForm = document.querySelector('.leave-form');
    const startDateInput = document.getElementById('start_date');
    const endDateInput = document.getElementById('end_date');
    const reasonInput = document.getElementById('reason');
    
    // Create an element to display feedback messages near the form
    const feedbackDiv = document.createElement('div');
    feedbackDiv.id = 'leave-feedback';
    feedbackDiv.className = 'alert';
    feedbackDiv.style.display = 'none';
    
    // Insert the feedback div right before the form submits
    if (leaveForm) {
        leaveForm.insertBefore(feedbackDiv, leaveForm.querySelector('button[type="submit"]'));
    }

    function showFeedback(message, type = 'danger') {
        feedbackDiv.textContent = message;
        feedbackDiv.className = `alert alert-${type}`; // Uses your custom CSS classes
        feedbackDiv.style.display = 'block';
    }

    function hideFeedback() {
        feedbackDiv.style.display = 'none';
    }

    // Function to calculate the number of days (for user info)
    function calculateDays() {
        const start = startDateInput.value;
        const end = endDateInput.value;

        if (start && end) {
            const dateStart = new Date(start);
            const dateEnd = new Date(end);
            
            // Calculate difference in milliseconds
            const diffTime = dateEnd.getTime() - dateStart.getTime();
            
            // Convert to days (add 1 day for inclusive count)
            const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24)) + 1; 

            if (diffDays > 0) {
                showFeedback(`You are requesting **${diffDays} day(s)** off.`, 'info');
            } else if (diffDays === 0) {
                 showFeedback(`You are requesting 1 day off.`, 'info');
            }
        }
    }

    // --- Main Validation Logic ---
    leaveForm.addEventListener('submit', (e) => {
        e.preventDefault(); // Stop the default submission initially
        hideFeedback(); // Clear previous messages
        
        const startDateValue = startDateInput.value;
        const endDateValue = endDateInput.value;
        const today = new Date();
        // Set today's time to midnight for fair comparison
        today.setHours(0, 0, 0, 0); 

        if (!startDateValue || !endDateValue || !reasonInput.value) {
            showFeedback('Please fill out all required fields.');
            return;
        }

        const dateStart = new Date(startDateValue);
        const dateEnd = new Date(endDateValue);
        
        // Validation 1: Start date cannot be in the past
        if (dateStart < today) {
            showFeedback('The start date cannot be in the past.');
            return;
        }

        // Validation 2: End date cannot be before the start date
        if (dateEnd < dateStart) {
            showFeedback('The end date must be the same as or after the start date.');
            return;
        }
        
        // If all checks pass, allow the form to submit
        e.currentTarget.submit(); 
    });
    
    // Add listeners to run calculations whenever dates change
    startDateInput.addEventListener('change', calculateDays);
    endDateInput.addEventListener('change', calculateDays);
});
