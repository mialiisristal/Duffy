# Kiisu keelemäng
# Mia-Liis Ristal ja Sheril Chrislyn Saar
# Kasutaja saab mängida kahte erinevat mängu: Hangman ja Pildimäng. Hangmanis peab kasutaja tähti pakkudes ära arvama sõna. Pildimängus peab kasutaja ära arvama, mis on pildil.
# sonavara.json peab olema samas kaustas, pildimäng kuvab praegu ainult pildifaili nime, mitte pilte, kuna pildid praegu puuduvad.

import random
import json

# Hangman
def peida_sona(sona, pakutud_tahed):
    """Tagastab sõne, kus pakkumata tähed on asendatud alakriipsudega."""
    loend = []
    for taht in sona:
        if taht in pakutud_tahed:
            loend.append(taht)
        else:
            loend.append("_")
    sone = " ".join(loend)
    return sone

def loe_valed_pakkumised(sona, pakutud_tahed):
    """Tagastab valede pakkumiste arvu."""
    valed = []
    for taht in pakutud_tahed:
        if taht not in sona:
            valed.append(taht)
    return len(valed)

def kas_voidetud(sona, pakutud_tahed):
    """Tagastab True, kui sõna on ära arvatud, muidu False."""
    for taht in sona:
        if taht not in pakutud_tahed:
            return False
    return True

def mangi_hangman(sona):
    """Käivitab Hangmani mängu terminalis."""
    pakutud_tahed = []
    lubatud_vead = 6
    while True:
        if loe_valed_pakkumised(sona, pakutud_tahed) >= lubatud_vead:
            print(f"Kahjuks kaotasid! Õige sõna oli: {sona}")
            break
        print(peida_sona(sona, pakutud_tahed))
        print("Eksimisvõimalusi alles:", lubatud_vead - loe_valed_pakkumised(sona, pakutud_tahed))
        taht = input("Sisesta üks täht: ").strip().lower()
        if taht in pakutud_tahed:
            print("Oled selle tähe juba pakkunud.")
            continue
        if len(taht) != 1 or not taht.isalpha():
            print("Palun sisesta ainult üks täht.")
            continue
        pakutud_tahed.append(taht)
        if kas_voidetud(sona, pakutud_tahed):
            print(f"Õige! Sõna oli: {sona}")
            break


# Pildimäng
def loe_sonavara(failinimi):
    """Tagastab sõnavara, mis on salvestatud JSON-failis."""
    with open(failinimi, encoding='utf-8') as f:
        return json.load(f)

def kontrolli_vastust(vastus, oige_sona):
    """Tagastab True, kui vastus on õige, muidu False."""
    if vastus.strip().lower() == oige_sona:
        return True
    else:
        return False

def vali_kusimus(sonavara):
    """Valib juhusliku küsimuse sõnavarast."""
    return random.choice(sonavara)

def mangi_voor(sonavara, kusimuste_arv, edusammud=None):
    """Käivitab pildimängu vooru terminalis, tagastab punktisumma."""
    punktid = 0
    for k in range(kusimuste_arv):
        kusimus = vali_kusimus(sonavara)
        vastus = input(f"Mis on sellel pildil: {kusimus['pilt']}? ")
        if kontrolli_vastust(vastus, kusimus["sona"]):
            punktid += 1
            print("Õige!")
        else:
            print(f"Vale! Õige vastus on: {kusimus['sona']}")
        if edusammud is not None:
            edusammud["pildi_nimetamine"] += 1
            salvesta_edusammud("edusammud.json", edusammud)
    return punktid


# Ühendamismäng
def loo_uhendamise_mang(sonavara, paaride_arv):
    """Tagastab segatud sõnade ja piltide loendid."""
    paaride_arv = min(paaride_arv, len(sonavara))
    valitud = random.sample(sonavara, paaride_arv)
    sonad = []
    pildid = []
    for i in valitud:
        sonad.append(i["sona"])
        pildid.append(i["pilt"])
    random.shuffle(sonad)
    random.shuffle(pildid)
    return sonad, pildid

def kontrolli_paari(sonavara, sona, pilt):
    """Kontrollib, kas sõna ja pilt moodustavad õige paari."""
    for kirje in sonavara:
        if kirje["sona"] == sona:
            if kirje["pilt"] == pilt:
                return True
            else:
                return False
    return False

def paku_paari(sonavara, sona, pilt, leitud_sonad):
    """Tagastab "oige", "vale" või "juba_leitud" ning õige paari korral täiendab leitud_sonad loendit."""
    if sona in leitud_sonad:
        return "juba_leitud"
    if kontrolli_paari(sonavara, sona, pilt):
        leitud_sonad.append(sona)
        return "oige"
    else:
        return "vale"

def mangi_uhendamine(sonavara, paaride_arv):
    """Käivitab ühendamismängu terminalis."""
    sonad, pildid = loo_uhendamise_mang(sonavara, paaride_arv)
    leitud_sonad = []
    print(sonad, pildid)
    while len(leitud_sonad) < len(sonad):
        sona = input("Sisesta sõna või lõpetamiseks 'q': ").strip()
        if sona.lower() == "q":
            break
        pilt = input("Sisesta pilt: ")
        if sona not in sonad or pilt not in pildid:
            print("Sisestatud sõna või pilt ei kuulu mängu.")
            continue
        tulemus = paku_paari(sonavara, sona, pilt, leitud_sonad)
        if tulemus == "oige":
            print("Õige paar!")
        elif tulemus == "vale":
            print("Vale paar!")
        else:
            print("See sõna on juba leitud!")
    if len(leitud_sonad) == len(sonad):
        print("Kõik paarid leitud!")
        return True
    else:
        return False


# Mälumäng
def loo_memory_mang(sonavara, paaride_arv):
    """Tagastab ühe segatud kaardipaki memory mänguks."""
    paaride_arv = min(paaride_arv, len(sonavara))
    valitud = random.sample(sonavara, paaride_arv)
    kaardipakk = []
    for i in valitud:
        kaardipakk.append({"paar": i["sona"], "tyyp": "sona", "sisu": i["sona"]})
        kaardipakk.append({"paar": i["sona"], "tyyp": "pilt", "sisu": i["pilt"]})
    random.shuffle(kaardipakk)
    return kaardipakk

def kas_memory_paar(kaardid, esimene, teine):
    """Kontrollib, kas kaks kaarti moodustavad memory mängus paari."""
    if esimene == teine:
        return False
    else:
        if kaardid[esimene]["paar"] == kaardid[teine]["paar"]:
            return True
        else:
            return False

def paku_memory_paari(kaardid, esimene, teine, leitud_kaardid):
    """Tagastab "oige", "vale", "sama_kaart" või "juba_leitud" ning õige paari korral täiendab leitud_kaardid loendit."""
    if esimene == teine:
        return "sama_kaart"
    if esimene in leitud_kaardid or teine in leitud_kaardid:
        return "juba_leitud"
    if kas_memory_paar(kaardid, esimene, teine):
        leitud_kaardid.append(esimene)
        leitud_kaardid.append(teine)
        return "oige"
    else:
        return "vale"

def mangi_memory(sonavara, paaride_arv):
    """Käivitab memory mängu terminalis."""
    kaardid = loo_memory_mang(sonavara, paaride_arv)
    leitud_kaardid = []
    while len(leitud_kaardid) < len(kaardid):
        for indeks, kaart in enumerate(kaardid):
            if indeks not in leitud_kaardid:
                print(f"{indeks}: ?")
            else:
                print(f"{indeks}: {kaart['sisu']}")
        try:
            esimene = int(input("Sisesta esimese kaardi indeks: "))
            teine = int(input("Sisesta teise kaardi indeks: "))
        except ValueError:
            print("Palun sisesta täisarvud.")
            continue
        if 0 <= esimene < len(kaardid) and 0 <= teine < len(kaardid):
            print(kaardid[esimene]["sisu"], kaardid[teine]["sisu"])
            tulemus = paku_memory_paari(kaardid, esimene, teine, leitud_kaardid)
            if tulemus == "oige":
                print("Õige paar!")
            elif tulemus == "vale":
                print("Vale paar!")
            elif tulemus == "sama_kaart":
                print("Sisestasid sama kaardi kaks korda!")
            else:
                print("See kaart on juba leitud!")
        else:
            print("Indeksid peavad olema vahemikus 0 kuni", len(kaardid) - 1)
        jätka = input("Jätkamiseks vajuta Enter, lõpetamiseks kirjuta 'q': ")
        if jätka == "q":
            break
    print("Mäng läbi! Leitud paaride arv:", len(leitud_kaardid) // 2)
    return len(leitud_kaardid) == len(kaardid)


# Edusammude salvestamine
def salvesta_edusammud(failinimi, edusammud):
    """Salvestab edusammud JSON faili."""
    with open(failinimi, "w", encoding="utf-8") as fail:
        json.dump(edusammud, fail, indent=2)

def loe_edusammud(failinimi):
    """Loeb edusammud JSON failist."""
    edusammud = {
        "hangman": 0,
        "pildi_nimetamine": 0,
        "uhendamine": 0,
        "malumang": 0
    }
    try:
        with open(failinimi, "r", encoding="utf-8") as fail:
            salvestatud = json.load(fail)
            edusammud.update(salvestatud)
    except (FileNotFoundError, json.JSONDecodeError):
        print("Edusammude faili ei leitud või see oli vigane. Kasutan algseisu.")
    return edusammud

if __name__ == "__main__":
    sonavara = loe_sonavara("sonavara.json")
    edusammud = loe_edusammud("edusammud.json")
    print(loe_edusammud("test_edusammud.json"))
    while True:
        print("1. Hangman")
        print("2. Pildimäng")
        print("3. Ühendamismäng")
        print("4. Mälumäng")
        print("0. Välju")
        valik = input("Vali mäng: ").strip()
        if valik == "1":
                sona = random.choice(sonavara)["sona"]
                mangi_hangman(sona)
                edusammud["hangman"] += 1
                salvesta_edusammud("edusammud.json", edusammud)
        elif valik == "2":
                voorud = int(input("Mitmele küsimusele soovid vastata? "))
                punktid = mangi_voor(sonavara, voorud, edusammud)
                print(f"Said {punktid}/{voorud} punkti.")
        elif valik == "3":
                try:
                    paarid = int(input("Mitme paariga soovid mängida? "))
                except ValueError:
                    print("Palun sisesta täisarv.")
                    continue
                if paarid < 1:
                    print("Palun sisesta positiivne paaride arv.")
                    continue
                lopetatud = mangi_uhendamine(sonavara, paarid)
                if lopetatud:
                    edusammud["uhendamine"] += 1
                    salvesta_edusammud("edusammud.json", edusammud)
        elif valik == "4":
                try:
                    paarid = int(input("Mitme paariga soovid mängida? "))
                except ValueError:
                    print("Palun sisesta täisarv.")
                    continue
                if paarid < 1:
                    print("Palun sisesta positiivne paaride arv.")
                    continue
                lopetatud = mangi_memory(sonavara, paarid)
                if lopetatud:
                    edusammud["malumang"] += 1
                    salvesta_edusammud("edusammud.json", edusammud)
        elif valik == "0":
                break
        else:
                print("Palun vali 1, 2, 3, 4 või 0.")