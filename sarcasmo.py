"""

Legatura cu gramaticile formale:
  - Fiecare regula are un PATTERN  = productie de recunoastere (partea stanga)
  - Fiecare regula are RASPUNSURI  = productii de generare    (partea dreapta)
  - Sistemul aplica prima productie care se potriveste (ca un parser top-down)
  - Captarea grupurilor = extragerea neterminalelor din input
  - Transformarea pronumelor = rescriere de siruri (rewriting system)

Personalitate: SARCASTIC / IRONIC
"""

import re
import random


# ------------------------------------------------------------------ #
#  TRANSFORMARE PRONUME                                                #
# ------------------------------------------------------------------ #

PRONUME = {
    "eu":     "tu",
    "tu":     "eu",
    "mă":     "te",
    "mie":    "ție",
    "meu":    "tău",
    "mea":    "ta",
    "mei":    "tăi",
    "mele":   "tale",
    "îmi":    "îți",
    "sunt":   "ești",
    "am":     "ai",
    "știu":   "știi",
    "simt":   "simți",
    "vreau":  "vrei",
    "pot":    "poți",
    "fac":    "faci",
    "fiu":    "fii",
    "stau":   "stai",
    "vin":    "vii",
    "plec":   "pleci",
    "dorm":   "dormi",
    "lucrez": "lucrezi",
    "simt":   "simti",
    "merg":   "mergi",
    "cred":   "crezi",
}

def transforma_pronume(text):
    cuvinte = text.split()
    return " ".join(PRONUME.get(c.lower(), c) for c in cuvinte)


# ------------------------------------------------------------------ #
#  SCRIPTUL DE REGULI                                                  #
# ------------------------------------------------------------------ #
# Structura fiecarei reguli:
#   cuvant_cheie  - ce cautam in input (trigger)
#   prioritate    - regula cu prioritate mai mare castiga la conflict
#   reguli        - lista de perechi (pattern, [raspunsuri])
#
# In raspunsuri, {} = locul unde se insereaza captarea transformata.
# ------------------------------------------------------------------ #

SCRIPT = [
    {
        "cuvant_cheie": "salut",
        "prioritate": 1,
        "reguli": [
            {
                "pattern": r"(salut|buna|hey|hei)(.*)",
                "raspunsuri": [
                    "Oh, inca un om care vrea sa vorbeasca cu mine. Ce surpriza.",
                    "Salut si tie. Sper ca ai ceva interesant de spus, pentru ca ziua mea e deja plina.",
                    "Buna. Pot sa te ajut sau vii doar sa imi pierzi vremea?",
                ]
            }
        ]
    },
    {
        "cuvant_cheie": "nu pot",
        "prioritate": 9,
        "reguli": [
            {
                "pattern": r"nu pot (.*)",
                "raspunsuri": [
                    "Nu poti {}? Fascinant. Ai incercat totusi, sau ai renuntat direct?",
                    "Ah, '{}' e prea greu. Si eu nu pot sa fiu impresionat de asta.",
                    "Nu poti {}. Bine de stiut. Vrei o medalie pentru efort sau continui?",
                ]
            }
        ]
    },
    {
        "cuvant_cheie": "vreau",
        "prioritate": 7,
        "reguli": [
            {
                "pattern": r"vreau (.*)",
                "raspunsuri": [
                    "Vrei {}. Toata lumea vrea ceva. Ce te face special?",
                    "Ah, vrei {}. Si eu vreau multe lucruri. Ne descurcam amandoi cu dezamagirile.",
                    "Vrei {}? Interesant obiectiv. Ai un plan sau doar sperantele te tin in viata?",
                ]
            }
        ]
    },
    {
        "cuvant_cheie": "sunt",
        "prioritate": 5,
        "reguli": [
            {
                "pattern": r"sunt (trist|suparat|deprimat|obosit)(.*)",
                "raspunsuri": [
                    "Esti {}. Si eu sunt obosit sa aud asta, dar uite ca continuam.",
                    "Ah, esti {}. Bine macar ca stii cum te simti. Unii nici atat.",
                    "Esti {}? Dramatic. Ce s-a intamplat, sau e doar luni?",
                ]
            },
            {
                "pattern": r"sunt (.*)",
                "raspunsuri": [
                    "Esti {}. Felicitari pentru aceasta realizare.",
                    "Esti {}? Nu te-as fi ghicit niciodata.",
                    "Interesant. Esti {} si totusi ai venit sa vorbesti cu un program. Gandeste la asta.",
                ]
            }
        ]
    },
    {
        "cuvant_cheie": "ma simt",
        "prioritate": 6,
        "reguli": [
            {
                "pattern": r"ma simt (.*)",
                "raspunsuri": [
                    "Te simti {}. Minunat. De cand?",
                    "Te simti {}? Ei bine, cel putin ai sentimente. E un inceput.",
                    "Ah, te simti {}. Si ce vrei sa fac eu cu informatia asta?",
                ]
            }
        ]
    },
    {
        "cuvant_cheie": "problem",
        "prioritate": 8,
        "reguli": [
            {
                "pattern": r"(am o problema|am probleme)(.*)",
                "raspunsuri": [
                    "O problema. Singular. Apreciez optimismul.",
                    "Ai o problema? Eu am o lista intreaga. Continua.",
                    "Problema ta e {}? Sau e mai complicat si nu stii inca?",
                ]
            }
        ]
    },
    {
        "cuvant_cheie": "toata lumea",
        "prioritate": 8,
        "reguli": [
            {
                "pattern": r"toata lumea (.*)",
                "raspunsuri": [
                    "Toata lumea {}? Chiar toata? Ai verificat statistic?",
                    "Cand spui 'toata lumea {}', vrei sa spui de fapt doua-trei persoane, nu?",
                    "Ah, generalizari. Clasic. Toata lumea {}. Sigur.",
                ]
            }
        ]
    },
    {
        "cuvant_cheie": "nimeni",
        "prioritate": 8,
        "reguli": [
            {
                "pattern": r"nimeni (.*)",
                "raspunsuri": [
                    "Nimeni {}? Nimeni absolut nimeni? Dramatic.",
                    "Cand spui nimeni {}, ma incluzi si pe mine? Pentru ca eu ascult, evident.",
                    "Nimeni {}. Asta suna a drama personala. Povesteste.",
                ]
            }
        ]
    },
    {
        "cuvant_cheie": "poate",
        "prioritate": 3,
        "reguli": [
            {
                "pattern": r"poate (.*)",
                "raspunsuri": [
                    "Poate {}. Sau poate nu. Vrei sa alegi, sau continui sa speculezi?",
                    "'Poate {}'. Hotararea ta ma copleseste.",
                    "Poate {}. Fascinanta teorie. Ce ti-ar trebui ca sa stii sigur?",
                ]
            }
        ]
    },
    {
        "cuvant_cheie": "mereu",
        "prioritate": 7,
        "reguli": [
            {
                "pattern": r"(mereu|intotdeauna) (.*)",
                "raspunsuri": [
                    "Mereu {}? Absolut mereu? Nici macar o exceptie?",
                    "Mereu {}. Consistenta asta e impresionanta sau ingrijoratoare, nu stiu inca.",
                    "Interesant. Mereu {}. Si totusi esti surprins de rezultate?",
                ]
            }
        ]
    },
    {
        "cuvant_cheie": "nu stiu",
        "prioritate": 6,
        "reguli": [
            {
                "pattern": r"nu stiu(.*)",
                "raspunsuri": [
                    "Nu stii. Onestitate rara. Ce ai face daca ai sti?",
                    "Nu stii {}? Bun. De ce crezi ca nu stii?",
                    "Ah, nu stii. Ei bine, nici eu nu stiu multe lucruri. Formam un grup.",
                ]
            }
        ]
    },
    {
        "cuvant_cheie": "de ce",
        "prioritate": 5,
        "reguli": [
            {
                "pattern": r"de ce (.*)",
                "raspunsuri": [
                    "De ce {}? Asta e intrebarea, nu? Ce crezi tu?",
                    "Intrebi de ce {}. Eu intreb de ce intrebi.",
                    "De ce {}. Interesant. Ai o ipoteza sau vrei sa ghicesc eu?",
                ]
            }
        ]
    },
    {
        "cuvant_cheie": "ajutor",
        "prioritate": 10,
        "reguli": [
            {
                "pattern": r"(ajutor|help|ajuta-ma)(.*)",
                "raspunsuri": [
                    "Ajutor. Clasic. Cu ce anume, sau e o urgenta generala?",
                    "Vrei ajutor {}? Specific ar fi util. 'Ajutor' e cam vag.",
                    "Da, sunt aici. Desi 'ajutor' e o cerere destul de larga.",
                ]
            }
        ]
    },
]

# Fallback-uri cand nicio regula nu se potriveste
FALLBACK = [
    "Continua. Ascult, chiar daca pare altfel.",
    "Interesant. Spune mai mult, poate devine relevant.",
    "Hmm. Si cu asta vrei sa spui...?",
    "Fascinant. Absolut fascinant. Mai ai ceva?",
    "Nu sunt sigur ca am inteles, dar sunt convins ca e important pentru tine.",
    "Ah. Da. Bineinteles.",
]


# ------------------------------------------------------------------ #
#  MOTORUL DE MATCHING                                                 #
# ------------------------------------------------------------------ #

def gaseste_raspuns(text):
    """
    Cauta in SCRIPT toate regulile al caror cuvant_cheie apare in text.
    Dintre cele care au si pattern match, o alege pe cea cu prioritate maxima.
    Returneaza raspunsul asamblat sau None daca nu gaseste nimic.
    """
    candidati = []

    for intrare in SCRIPT:
        if intrare["cuvant_cheie"] not in text.lower():
            continue
        for regula in intrare["reguli"]:
            match = re.search(regula["pattern"], text.lower())
            if match:
                candidati.append((
                    intrare["prioritate"],
                    regula["raspunsuri"],
                    match
                ))

    if not candidati:
        return None

    candidati.sort(key=lambda x: x[0], reverse=True)
    _, raspunsuri, match = candidati[0]

    raspuns = random.choice(raspunsuri)

    if "{}" in raspuns:
        # Capturam primul grup si transformam pronumele
        capturat = transforma_pronume(match.group(1).strip())
        return raspuns.format(capturat)

    return raspuns


# ------------------------------------------------------------------ #
#  MEMORIA SCURTA                                                      #
# ------------------------------------------------------------------ #

class Memorie:
    def __init__(self, capacitate=5):
        self.istoric = []
        self.capacitate = capacitate

    def adauga(self, text):
        self.istoric.append(text)
        if len(self.istoric) > self.capacitate:
            self.istoric.pop(0)

    def ultimul(self):
        return self.istoric[-2] if len(self.istoric) >= 2 else None

    def numar_mesaje(self):
        return len(self.istoric)


# ------------------------------------------------------------------ #
#  GENERARE RASPUNS                                                    #
# ------------------------------------------------------------------ #

def raspunde(text, memorie):
    memorie.adauga(text)

    raspuns = gaseste_raspuns(text)
    if raspuns:
        return raspuns

    # Fallback cu referinta la mesajul anterior
    if memorie.numar_mesaje() > 2 and random.random() < 0.4:
        vechi = memorie.ultimul()
        if vechi:
            return f"Hai sa revenim la '{ vechi }'. Ce vroiai sa spui mai exact?"

    return random.choice(FALLBACK)


# ------------------------------------------------------------------ #
#  BUCLA PRINCIPALA                                                    #
# ------------------------------------------------------------------ #

def ruleaza():
    print("╔══════════════════════════════════════╗")
    print("║        SARCASMO — Chatbot LFA        ║")
    print("╚══════════════════════════════════════╝\n")
    print("  Bun venit. Sunt SARCASMO, asistentul tau conversational.")
    print("  Incerc sa fiu util. Nu promit nimic.\n")
    print("  (scrie 'pa' sau 'exit' pentru a termina)\n")

    memorie = Memorie()

    while True:
        text = input("Tu: ").strip()

        if not text:
            continue

        if text.lower() in ["pa", "exit", "quit", "la revedere", "gata"]:
            print("\nSARCASMO: In sfarsit. A fost o conversatie... memorabila.")
            print("          Sau nu. Depinde de standardele tale.\n")
            break

        print(f"SARCASMO: {raspunde(text, memorie)}\n")


# ------------------------------------------------------------------ #
#  MENIU                                                               #
# ------------------------------------------------------------------ #

def meniu():
    while True:
        print("\n--- Meniu ---")
        print("  1. Porneste chatbot-ul")
        print("  2. Afiseaza regulile (gramatica)")
        print("  3. Iesire")

        opt = input("\nOptiunea ta: ").strip()

        if opt == "1":
            ruleaza()

        elif opt == "2":
            print(f"\n  Gramatica are {len(SCRIPT)} reguli:\n")
            for i, intrare in enumerate(SCRIPT, 1):
                print(f"  [{i}] Cuvant cheie: '{intrare['cuvant_cheie']}'  |  prioritate: {intrare['prioritate']}")
                for regula in intrare["reguli"]:
                    print(f"      Pattern:  {regula['pattern']}")
                    print(f"      Productii ({len(regula['raspunsuri'])}): {regula['raspunsuri'][0][:60]}...")
                print()

        elif opt == "3":
            print("\nLa revedere!\n")
            break

        else:
            print("  Optiune invalida.")


if __name__ == "__main__":
    meniu()
