(function(){
  const farmerId = localStorage.getItem("farmer_id");
  if (!farmerId) {
    window.location.replace("index.html");
  }
})();
