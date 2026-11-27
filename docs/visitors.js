// Set this to your visitor Worker's HTTPS URL when you enable the public site.
const visitorEndpoint = "";
async function showReadership() {
  if (!visitorEndpoint || location.origin !== "https://shi30.github.io") return;
  const summary = document.querySelector("#visitor-summary");
  try {
    let id;
    try {
      id = localStorage.getItem("shi30-reader") || crypto.randomUUID();
      localStorage.setItem("shi30-reader",id);
    } catch { /* Display totals when browser storage is unavailable. */ }
    const response = await fetch(visitorEndpoint, id ? {method:"POST", body:id,credentials:"omit"} : {credentials:"omit"});
    if (!response.ok) throw Error("Statistics unavailable");
    const {countries} = await response.json();
    const names = new Intl.DisplayNames(["en"],{type:"region"});
    const total = countries.reduce((sum,row)=>sum+row.count,0);
    summary.textContent = total.toLocaleString() + " visiting browser" + (total===1 ? "" : "s") + " since launch. Each browser is counted once, by the approximate country of its first visit.";
    for (const row of countries) {
      const li=document.createElement("li");
      li.textContent=(row.country==="ZZ" ? "Unknown location" : names.of(row.country))+" · "+row.count.toLocaleString();
      document.querySelector("#countries").append(li);
    }
  } catch { summary.textContent = "Visitor statistics are temporarily unavailable."; }
}
showReadership();
