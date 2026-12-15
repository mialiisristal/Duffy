// Ai
console.log("Memory JS töötab!");
const kaardid = document.querySelectorAll('.memory_kaart');
const punktid = document.getElementById("paarid");
const teade = document.getElementById("memory_teade");


let esimene = null;
let teine = null;
let lukus = false;

// Kaartidele klikkimine
kaardid.forEach(kaart => {
    kaart.addEventListener("click", async () => {

        if (lukus || kaart.classList.contains("avatud")) {
            return;
        }

        kaart.classList.add("avatud");

        if (esimene === null) {
            esimene = kaart;
            return;
        }

        teine = kaart;
        lukus = true;

        // Saadame valitud kaardid Pythonile
        const vastus = await fetch("/memory/paku", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                esimene: Number(esimene.dataset.indeks),
                teine: Number(teine.dataset.indeks)
            })
        });

        const andmed = await vastus.json();

        if (andmed.tulemus === "oige") {
            esimene.classList.add("leitud");
            teine.classList.add("leitud");

            punktid.textContent = andmed.paarid;
            teade.textContent = "Õige paar! 😽";

            if (andmed.voit) {
                teade.textContent = "Kõik paarid leitud! 🎉";
            }

            esimene = null;
            teine = null;
            lukus = false;

        } else {
            teade.textContent = "Proovi uuesti!";

            setTimeout(() => {
                esimene.classList.remove("avatud");
                teine.classList.remove("avatud");

                esimene = null;
                teine = null;
                lukus = false;

            }, 1000);
        }
    });
});

// Uue mängu alustamine
document.getElementById("memory_uus").addEventListener("click", () => {
    window.location.href = "/memory/uus";
});