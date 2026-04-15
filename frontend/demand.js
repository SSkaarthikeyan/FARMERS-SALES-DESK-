async function loadDemandData() {
  const res = await fetch("http://127.0.0.1:5000/farmers");
  const farmers = await res.json();

  // Count crops
  const cropCounts = {};
  farmers.forEach(f => {
    if (f.crops) {
      const crops = f.crops.split(",").map(c => c.trim());
      crops.forEach(crop => {
        cropCounts[crop] = (cropCounts[crop] || 0) + 1;
      });
    }
  });

  const labels = Object.keys(cropCounts);
  const values = Object.values(cropCounts);

  // Display chart
  new Chart(document.getElementById("demandChart"), {
    type: "bar",
    data: {
      labels,
      datasets: [{
        label: "Number of Farmers Growing",
        data: values,
        backgroundColor: "#4caf50"
      }]
    }
  });

  // Market Insight Text
  const highestCrop = labels[values.indexOf(Math.max(...values))];
  document.getElementById("marketMessage").textContent =
    `⚠️ Most farmers grow **${highestCrop}**, meaning supply is high. 
     Consider promoting crops with lower supply for better profits.`;
}

loadDemandData();
