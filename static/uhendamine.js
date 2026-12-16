const sonad = document.querySelectorAll(".uhendamise_sona");
const pildid = document.querySelectorAll(".uhendamise_pilt");
const jooned = document.getElementById("uhendamise_jooned");
const punktid = document.getElementById("uhendamise_paarid");
const teade = document.getElementById("uhendamise_teade");

console.log("Sõnad:", sonad.length);
console.log("Pildid:", pildid.length);
console.log("SVG:", jooned);
console.log("Punktid:", punktid);
console.log("Teade:", teade);

let valitudSona = null;
let lukus = false;

// Joonistab sõna ja pildi vahele ühendusjoone AI abil tehtud
function joonistaJoon(sona, pilt, varv) {
    const laud = jooned.getBoundingClientRect();
    const s = sona.getBoundingClientRect();
    const p = pilt.getBoundingClientRect();

    const joon = document.createElementNS(
        "http://www.w3.org/2000/svg", "line"
    );

    joon.setAttribute("x1", s.right - laud.left);
    joon.setAttribute("y1", s.top + s.height / 2 - laud.top);

    joon.setAttribute("x2", p.left - laud.left);
    joon.setAttribute("y2", p.top + p.height / 2 - laud.top);

    joon.setAttribute("stroke", varv);
    joon.setAttribute("stroke-width", "3");
    joon.setAttribute("stroke-linecap", "round");

    jooned.appendChild(joon);

    return joon;
}
// Sõna valimine
sonad.forEach(sona => {
    sona.addEventListener("click", () => {
        if (lukus || sona.classList.contains("leitud")) {
            return;
        }

        sonad.forEach(s => s.classList.remove("valitud"));

        valitudSona = sona;
        sona.classList.add("valitud");
    });
});

// Pildi valimine
pildid.forEach(pilt => {
    pilt.addEventListener("click", async () => {
        if (lukus || valitudSona === null || pilt.classList.contains("leitud")) {
            return;
        }

        lukus = true;

        // Saadame valitud paari Pythonile
        const vastus = await fetch("/uhendamine/paku", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                sona: valitudSona.dataset.sona,
                pilt: pilt.dataset.pilt
            })
        });

        const andmed = await vastus.json();

        if (andmed.tulemus === "oige") {
            joonistaJoon(valitudSona, pilt, "#75aa68");

            valitudSona.classList.add("leitud");
            pilt.classList.add("leitud");

            punktid.textContent = andmed.paarid;
            teade.textContent = "Õige paar! 😽";

            if (andmed.voit) {
                teade.textContent = "Kõik paarid leitud! 🎉";
            }

        } else {
            const joon = joonistaJoon(valitudSona, pilt, "#e57373");

            teade.textContent = "Proovi uuesti!";

            setTimeout(() => {
                joon.remove();
            }, 1000);
        }

        valitudSona.classList.remove("valitud");
        valitudSona = null;
        lukus = false;
    });
});

// Uue mängu alustamine
document.getElementById("uhendamine_uus").addEventListener("click", () => {
    window.location.href = "/uhendamine/uus";
});