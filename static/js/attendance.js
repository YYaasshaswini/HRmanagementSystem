document.addEventListener('DOMContentLoaded', () => {
    // 1. Live Clock Synchronization
    const clockElement = document.getElementById('current-time-display');
    
    function updateClock() {
        const now = new Date();
        // Format the time as HH:MM:SS
        const timeString = now.toLocaleTimeString('en-US', { 
            hour: '2-digit', 
            minute: '2-digit', 
            second: '2-digit', 
            hour12: true 
        });
        if (clockElement) {
            clockElement.textContent = timeString;
        }
    }

    // Update the clock every second
    setInterval(updateClock, 1000);
    updateClock(); // Initial call to display time immediately

    // 2. Shift Duration Calculation (Live)
    const checkInTimeElement = document.getElementById('check-in-time');
    const durationElement = document.getElementById('shift-duration');
    
    if (checkInTimeElement && durationElement) {
        // The check-in time is rendered by Flask, e.g., "15:30:00"
        const checkInTimeStr = checkInTimeElement.dataset.time; 
        
        // Only run if the employee has actually checked in
        if (checkInTimeStr) {
            // Function to parse HH:MM:SS string into a Date object for today
            function parseTime(timeStr) {
                const [hours, minutes, seconds] = timeStr.split(':').map(Number);
                const date = new Date();
                date.setHours(hours, minutes, seconds, 0);
                return date;
            }

            const checkInDate = parseTime(checkInTimeStr);

            function updateDuration() {
                const now = new Date();
                // Calculate difference in milliseconds
                const diffMs = now.getTime() - checkInDate.getTime(); 

                if (diffMs < 0) return; // Should not happen if time is set correctly

                // Convert milliseconds to hours, minutes, and seconds
                const totalSeconds = Math.floor(diffMs / 1000);
                const hours = Math.floor(totalSeconds / 3600);
                const minutes = Math.floor((totalSeconds % 3600) / 60);
                const seconds = totalSeconds % 60;

                durationElement.textContent = 
                    `${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
            }

            // Update duration every second
            setInterval(updateDuration, 1000);
            updateDuration(); // Initial call
        } else {
             durationElement.textContent = '00:00:00';
        }
    }
});
