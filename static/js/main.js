
document.addEventListener("DOMContentLoaded", function () {
    initializeDashboard();
});

/* =====================================
   DASHBOARD INITIALIZATION
===================================== */

async function initializeDashboard() {
    const courseCanvas = document.getElementById("courseChart");
    const attendanceCanvas = document.getElementById("attendanceChart");

    // Charts only appear on the dashboard.
    if (!courseCanvas && !attendanceCanvas) {
        return;
    }

    if (typeof Chart === "undefined") {
        console.error("Chart.js was not loaded.");
        showChartError();
        return;
    }

    try {
        const response = await fetch("/api/summary", {
            method: "GET",
            headers: {
                "Accept": "application/json"
            },
            credentials: "same-origin"
        });

        if (!response.ok) {
            throw new Error(
                "Dashboard API request failed: " + response.status
            );
        }

        const data = await response.json();

        validateDashboardData(data);

        if (courseCanvas) {
            createCourseChart(data);
        }

        if (attendanceCanvas) {
            createAttendanceChart(data);
        }

    } catch (error) {
        console.error("Dashboard loading error:", error);
        showChartError();
    }
}

/* =====================================
   DATA VALIDATION
===================================== */

function validateDashboardData(data) {
    if (!data || typeof data !== "object") {
        throw new Error("Invalid dashboard response.");
    }

    const requiredArrays = [
        "course_names",
        "course_enrollments",
        "attendance_labels",
        "attendance_values"
    ];

    requiredArrays.forEach(function (key) {
        if (!Array.isArray(data[key])) {
            throw new Error("Invalid dashboard field: " + key);
        }
    });

    if (data.course_names.length !== data.course_enrollments.length) {
        throw new Error("Course data lengths do not match.");
    }

    if (data.attendance_labels.length !== data.attendance_values.length) {
        throw new Error("Attendance data lengths do not match.");
    }
}

/* =====================================
   COURSE ENROLLMENT CHART
===================================== */

function createCourseChart(data) {
    const canvas = document.getElementById("courseChart");

    if (!canvas) return;

    const context = canvas.getContext("2d");

    if (canvas.chartInstance) {
        canvas.chartInstance.destroy();
    }

    const labels = data.course_names;
    const values = data.course_enrollments.map(function (value) {
        return Number(value) || 0;
    });

    canvas.chartInstance = new Chart(context, {
        type: "bar",

        data: {
            labels: labels,

            datasets: [{
                label: "Student Enrollments",
                data: values,
                backgroundColor: "#7564ed",
                hoverBackgroundColor: "#5141cf",
                borderRadius: 7,
                borderSkipped: false,
                maxBarThickness: 48
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    display: false
                },

                tooltip: {
                    enabled: true
                }
            },

            scales: {
                x: {
                    grid: {
                        display: false
                    },

                    ticks: {
                        color: "#85859b",
                        font: {
                            family: "DM Sans",
                            size: 10
                        }
                    }
                },

                y: {
                    beginAtZero: true,

                    ticks: {
                        precision: 0,
                        color: "#85859b",
                        font: {
                            family: "DM Sans",
                            size: 10
                        }
                    },

                    grid: {
                        color: "#eeeeF5"
                    }
                }
            }
        }
    });
}

/* =====================================
   ATTENDANCE CHART
===================================== */

function createAttendanceChart(data) {
    const canvas = document.getElementById("attendanceChart");

    if (!canvas) return;

    const context = canvas.getContext("2d");

    if (canvas.chartInstance) {
        canvas.chartInstance.destroy();
    }

    const labels = data.attendance_labels;

    const values = data.attendance_values.map(function (value) {
        return Number(value) || 0;
    });

    canvas.chartInstance = new Chart(context, {
        type: "doughnut",

        data: {
            labels: labels,

            datasets: [{
                label: "Attendance",
                data: values,
                backgroundColor: [
                    "#18a779",
                    "#f06b78"
                ],
                hoverOffset: 8,
                borderWidth: 3,
                borderColor: "#ffffff"
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            cutout: "68%",

            plugins: {
                legend: {
                    position: "bottom",

                    labels: {
                        padding: 20,
                        usePointStyle: true,
                        color: "#69697f",
                        font: {
                            family: "DM Sans",
                            size: 11
                        }
                    }
                },

                tooltip: {
                    enabled: true
                }
            }
        }
    });
}

/* =====================================
   ERROR HANDLING
===================================== */

function showChartError() {
    const courseCanvas = document.getElementById("courseChart");
    const attendanceCanvas = document.getElementById("attendanceChart");

    [courseCanvas, attendanceCanvas].forEach(function (canvas) {
        if (!canvas) return;

        const container = canvas.parentElement;

        if (container) {
            container.innerHTML =
                '<div class="empty-state">' +
                '<span>!</span>' +
                '<h3>Unable to load chart</h3>' +
                '<p>Please refresh the dashboard and try again.</p>' +
                '</div>';
        }
    });
}
