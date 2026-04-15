async function predictCrop() {
  const data = {
    N: document.getElementById("nitrogen").value,
    P: document.getElementById("phosphorus").value,
    K: document.getElementById("potassium").value,
    temperature: document.getElementById("temperature").value,
    humidity: document.getElementById("humidity").value,
    ph: document.getElementById("ph").value,
    rainfall: document.getElementById("rainfall").value
  };

  const res = await fetch("http://localhost:5000/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });

  const result = await res.json();

  const resultDiv = document.getElementById("result");
  resultDiv.style.display = "block";
  resultDiv.innerHTML = `
    <strong>Recommended Crop:</strong> ${result.crop}<br><br>
    🌾 <strong>Predicted Demand Trend:</strong> ${result.demand}<br>
    💰 <strong>Financial Forecast:</strong> ${result.trend}
  `;
}
