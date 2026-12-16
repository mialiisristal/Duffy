from flask import Flask, render_template, request, session, redirect, url_for
from mangud import (
    peida_sona, loe_valed_pakkumised, kas_voidetud,
    loe_sonavara, vali_kusimus, kontrolli_vastust,
    loe_edusammud, salvesta_edusammud,
    loo_memory_mang, paku_memory_paari,
    loo_uhendamise_mang, paku_paari,
)

app = Flask(__name__)
app.secret_key = "mingi-juhuslik-tekst-siia"

#  Menüü 
@app.route("/")
def menuu():
    return render_template("menuu.html")

# Kirjuta nimi 
@app.route("/nimi")
def nimi():
    if "nimi_kusimus" not in session:
        session["nimi_kusimus"] = vali_kusimus(loe_sonavara("sonavara.json"))
        session["nimi_salvestatud"] = False
    return render_template(
        "kirjuta_nimi.html",
        kusimus=session["nimi_kusimus"],
        tulemus=session.pop("nimi_tulemus", None),
    )

@app.route("/nimi/vasta", methods=["POST"])

def nimi_vasta():
    kusimus = session.get("nimi_kusimus")
    if kusimus:
        oige = kontrolli_vastust(request.form["vastus"], kusimus["sona"])
        session["nimi_tulemus"] = {"oige": oige, "sona": kusimus["sona"]}
        if not session.get("nimi_salvestatud", False):
            edusammud = loe_edusammud("edusammud.json")
            edusammud["pildi_nimetamine"] += 1
            salvesta_edusammud("edusammud.json", edusammud)
            session["nimi_salvestatud"] = True
    return redirect(url_for("nimi"))

@app.route("/nimi/uus") #kustutab mängu info et saaks järgmisele lehele värske infoga minna
def nimi_uus():
    session.pop("nimi_kusimus", None)
    session.pop("nimi_tulemus", None)
    return redirect(url_for("nimi"))

# Hangman 
@app.route("/hangman")
def hangman():
    if "sona" not in session or "pilt" not in session: #AI
        kusimus = vali_kusimus(loe_sonavara("sonavara.json"))
        session["sona"] = kusimus["sona"]
        session["pilt"] = kusimus["pilt"]
        session["pakutud"] = []
        session["hangman_salvestatud"] = False

    sona = session["sona"]
    pakutud = session["pakutud"]
    valesid = loe_valed_pakkumised(sona, pakutud)

    return render_template(
        "hangman.html",
        kusimus={"pilt": session["pilt"]},
        peidetud=peida_sona(sona, pakutud),
        alles=max(0, 6 - valesid),
        voit=kas_voidetud(sona, pakutud),
        kaotus=valesid >= 6,
        sona=sona,
        pakutud=pakutud,
    )

@app.route("/hangman/paku", methods=["POST"])
def hangman_paku():
    if "sona" not in session or "pakutud" not in session:
        return redirect(url_for("hangman"))

    sona = session["sona"]
    pakutud = session["pakutud"]

    if kas_voidetud(sona, pakutud) or loe_valed_pakkumised(sona, pakutud) >= 6:
        return redirect(url_for("hangman"))
    
    taht = request.form["taht"].strip().lower()
    if len(taht) == 1 and taht.isalpha() and taht not in session["pakutud"]:
        session["pakutud"] = session["pakutud"] + [taht]
    sona = session["sona"]
    pakutud = session["pakutud"]
    lopetatud = kas_voidetud(sona, pakutud) or loe_valed_pakkumised(sona, pakutud) >= 6
    if lopetatud and not session.get("hangman_salvestatud", False):
        edusammud = loe_edusammud("edusammud.json")
        edusammud["hangman"] += 1
        salvesta_edusammud("edusammud.json", edusammud)
        session["hangman_salvestatud"] = True
    return redirect(url_for("hangman"))

@app.route("/hangman/uus")
def hangman_uus():
    session.pop("sona", None)
    session.pop("pakutud", None)
    session.pop("pilt", None)
    return redirect(url_for("hangman"))

# Teised lehed mida praegu veel pole
@app.route("/memory")
def memory():
    if "memory_kaardid" not in session:
        sonavara = loe_sonavara("sonavara.json")
        session["memory_kaardid"] = loo_memory_mang(sonavara, 6)
        session["memory_leitud"] = []
        session["memory_salvestatud"] = False

    return render_template(
        "memory.html",
        kaardid=session["memory_kaardid"],
        leitud=session["memory_leitud"]
    )
@app.route("/memory/paku", methods=["POST"])
def memory_paku():
    andmed = request.get_json()
    esimene = andmed["esimene"]
    teine = andmed["teine"]

    kaardid = session["memory_kaardid"]
    leitud = session["memory_leitud"]

    tulemus = paku_memory_paari(
        kaardid, esimene, teine, leitud
    )

    session["memory_leitud"] = leitud
    if len(leitud) == len(kaardid) and not session.get("memory_salvestatud", False):
        edusammud = loe_edusammud("edusammud.json")
        edusammud["malumang"] += 1
        salvesta_edusammud("edusammud.json", edusammud)
        session["memory_salvestatud"] = True

    return {
        "tulemus": tulemus,
        "paarid": len(leitud) // 2,
        "voit": len(leitud) == len(kaardid)
    }
@app.route("/memory/uus")
def memory_uus():
    session.pop("memory_kaardid", None)
    session.pop("memory_leitud", None)
    return redirect(url_for("memory"))

@app.route("/uhendamine")
def uhendamine():
    if "uhendamine_sonad" not in session:
        sonavara = loe_sonavara("sonavara.json")
        sonad, pildid = loo_uhendamise_mang(sonavara, 6)

        session["uhendamine_sonad"] = sonad
        session["uhendamine_pildid"] = pildid
        session["uhendamine_leitud"] = []
        session["uhendamine_salvestatud"] = False

    return render_template(
        "uhendamine.html",
        sonad=session["uhendamine_sonad"],
        pildid=session["uhendamine_pildid"],
        leitud=session["uhendamine_leitud"]
    )
@app.route("/uhendamine/paku", methods=["POST"])
def uhendamine_paku():
    andmed = request.get_json()
    sona = andmed["sona"]
    pilt = andmed["pilt"]

    sonavara = loe_sonavara("sonavara.json")
    leitud = session["uhendamine_leitud"]

    if sona not in session["uhendamine_sonad"] or pilt not in session["uhendamine_pildid"]:
        return {"tulemus": "vale"}, 400

    tulemus = paku_paari(sonavara, sona, pilt, leitud)

    session["uhendamine_leitud"] = leitud
    if len(leitud) == len(session["uhendamine_sonad"]) and not session.get("uhendamine_salvestatud", False):
        edusammud = loe_edusammud("edusammud.json")
        edusammud["uhendamine"] += 1
        salvesta_edusammud("edusammud.json", edusammud)
        session["uhendamine_salvestatud"] = True

    return {
        "tulemus": tulemus,
        "paarid": len(leitud),
        "voit": len(leitud) == len(session["uhendamine_sonad"])
    }


@app.route("/uhendamine/uus")
def uhendamine_uus():
    session.pop("uhendamine_sonad", None)
    session.pop("uhendamine_pildid", None)
    session.pop("uhendamine_leitud", None)

    return redirect(url_for("uhendamine"))
if __name__ == "__main__":
    app.run(debug=True)