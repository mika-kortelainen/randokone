// Painikkeiden puoli luetaan ennen piirtoa, jotta ne eivät hypähdä. Tieto pysyy laitteella.
// Oma tiedostonsa, jotta sivulla ei ole rivinsisäistä koodia (tiukka Content-Security-Policy).
try {
  if (localStorage.getItem("randokone-katisyys") === "vasen") {
    document.documentElement.dataset.katisyys = "vasen";
  }
} catch {}
