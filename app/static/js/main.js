// Initialize tooltips
document.addEventListener('DOMContentLoaded', function() {
    // Enable Bootstrap tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Auto-hide alerts after 5 seconds
    var alerts = document.querySelectorAll('.alert');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    // Calculate remaining amount when values change
    const totalAmount = document.getElementById('totalAmount');
    const advanceAmount = document.getElementById('advanceAmount');
    const remainingAmount = document.getElementById('remainingAmount');

    if (totalAmount && advanceAmount && remainingAmount) {
        function calculateRemaining() {
            const total = parseFloat(totalAmount.value) || 0;
            const advance = parseFloat(advanceAmount.value) || 0;
            const remaining = total - advance;
            remainingAmount.value = remaining.toFixed(2);
        }

        totalAmount.addEventListener('input', calculateRemaining);
        advanceAmount.addEventListener('input', calculateRemaining);
    }
});

// Confirm before delete
function confirmDelete(event) {
    if (!confirm('Are you sure you want to delete this item? This action cannot be undone.')) {
        event.preventDefault();
    }
}

// Initialize datepickers
document.addEventListener('DOMContentLoaded', function() {
    // This will be used if you include a datepicker library
    const dateInputs = document.querySelectorAll('.datepicker');
    dateInputs.forEach(function(input) {
        // Initialize datepicker here if you're using one
    });
});