const dataElement = document.getElementById("temperature-data");
const chartElement = document.getElementById("temperature-chart");

if (typeof Chart === "undefined") {
  document.getElementById("chart-error").hidden = false;
} else {
  const points = JSON.parse(dataElement.textContent);
  new Chart(chartElement, {
    type: "line",
    data: {
      labels: points.map((point) => point.time),
      datasets: [{
        label: "Temperature (°C)",
        data: points.map((point) => point.temperature),
        borderColor: "#07566d",
        backgroundColor: "#07566d",
        pointRadius: 3,
      }],
    },
    options: {
      maintainAspectRatio: false,
      scales: {
        x: { title: { display: true, text: "Reading time (ET)" } },
        y: { title: { display: true, text: "Temperature (°C)" } },
      },
    },
  });
}
