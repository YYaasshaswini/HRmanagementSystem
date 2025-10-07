// JavaScript specific to Employee Management module (e.g., handling document upload forms, filtering employee lists)

// Example: Functionality for confirming deletion
document.addEventListener('DOMContentLoaded', () => {
    const deleteButtons = document.querySelectorAll('.btn-action.delete');
    deleteButtons.forEach(button => {
        button.addEventListener('click', (e) => {
            if (!confirm('Are you sure you want to delete this employee record?')) {
                e.preventDefault();
            }
        });
    });
});