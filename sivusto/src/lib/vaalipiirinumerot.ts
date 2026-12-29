// Vaalipiirien viralliset numerot (vaalilaki 5 §, voimassa vuoden 2015 vaaleista alkaen).
// Rakennettu aineisto ei vielä sisällä numeroa, joten se on toistaiseksi tässä.

const NUMEROT: Record<string, string> = {
  "helsingin-vaalipiiri": "01",
  "uudenmaan-vaalipiiri": "02",
  "varsinais-suomen-vaalipiiri": "03",
  "satakunnan-vaalipiiri": "04",
  "ahvenanmaan-maakunnan-vaalipiiri": "05",
  "hameen-vaalipiiri": "06",
  "pirkanmaan-vaalipiiri": "07",
  "kaakkois-suomen-vaalipiiri": "08",
  "savo-karjalan-vaalipiiri": "09",
  "vaasan-vaalipiiri": "10",
  "keski-suomen-vaalipiiri": "11",
  "oulun-vaalipiiri": "12",
  "lapin-vaalipiiri": "13",
};

export function vaalipiirinumero(tunnus: string): string | null {
  return NUMEROT[tunnus] ?? null;
}
