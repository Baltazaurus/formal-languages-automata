"""
PDA - Pushdown Automaton + Joc Text-Based Medieval

Modelul PDA:
  - Stari     = camerele din joc + stari speciale (FINAL_BUN, FINAL_RAU)
  - Alfabet   = comenzile jucatorului (nord, sud, est, vest, ia, examineaza)
  - Stiva     = inventarul jucatorului (dovada actiunilor facute)
  - Tranzitii = (stare, simbol_intrare, varf_stiva) -> (stare_noua, operatie_stiva)
  - Acceptare = starea FINAL_BUN

Semantica stivei:
  - PUSH(CHEIE)   -- ai luat cheia din pivnita
  - PUSH(POTIUNE) -- ai luat potiunea din biblioteca (cu cheia in inventar)
  - Stiva finala cu POTIUNE = ai urmat calea corecta -> FINAL_BUN
  - Stiva fara POTIUNE     = ai sarit pasi -> FINAL_RAU

Operatii pe stiva:
  PUSH(x) - pune x pe stiva
  POP     - scoate varful
  NOP     - nu modifica stiva
"""

# ------------------------------------------------------------------ #
#  MOTORUL PDA                                                         #
# ------------------------------------------------------------------ #

STIVA_VIDA = "$"


class PDA:
    def __init__(self):
        self.stari = []
        self.alfabet_intrare = []
        self.alfabet_stiva = []
        self.tranzitii = {}
        # (stare, simbol, varf_stiva) -> (stare_noua, operatie)
        # operatie = ("PUSH", x) | ("POP",) | ("NOP",)
        self.stare_initiala = ""
        self.stari_finale = []
        self.stiva = [STIVA_VIDA]
        self.stare_curenta = ""

    def reset(self):
        self.stiva = [STIVA_VIDA]
        self.stare_curenta = self.stare_initiala

    def varf(self):
        return self.stiva[-1] if self.stiva else STIVA_VIDA

    def push(self, simbol):
        self.stiva.append(simbol)

    def pop(self):
        if len(self.stiva) > 1:
            return self.stiva.pop()
        return None

    def aplica_operatie(self, operatie):
        if operatie[0] == "PUSH":
            self.push(operatie[1])
        elif operatie[0] == "POP":
            self.pop()

    def tranziteaza(self, simbol):
        cheie = (self.stare_curenta, simbol, self.varf())
        cheie_wild = (self.stare_curenta, simbol, "*")
        tranzitie = self.tranzitii.get(cheie) or self.tranzitii.get(cheie_wild)
        if tranzitie is None:
            return False
        stare_noua, operatie = tranzitie
        self.aplica_operatie(operatie)
        self.stare_curenta = stare_noua
        return True

    def acceptat(self):
        return self.stare_curenta in self.stari_finale

    def stiva_str(self):
        continut = [x for x in self.stiva if x != STIVA_VIDA]
        return "[" + ", ".join(continut) + "]" if continut else "[gol]"


# ------------------------------------------------------------------ #
#  DEFINITIA JOCULUI                                                   #
# ------------------------------------------------------------------ #

CAMERE = {
    "padure":        "Esti intr-o padure intunecata. Copacii fosnesc amenintator.",
    "poarta":        "Poarta masiva a castelului. Ferecata cu un lacat ruginit.",
    "curte":         "Curtea castelului. Iarba crescuta, o fantana parasita in centru.",
    "turn_nord":     "Turnul de nord. Scari spiralate duc in sus. Miros de mucegai.",
    "pivnita":       "Pivnita. Butoaie putrezite si... o CHEIE pe jos!",
    "sala_garda":    "Sala garzilor. Mese rastumate, armuri ruginite pe pereti.",
    "capela":        "Capela parasita. Lumina filtrata printr-un vitraliu spart.",
    "biblioteca":    "Biblioteca. Carti putrezite, dar pe un raft - o POTIUNE stralucitoare!",
    "temnita":       "Temnita. Celule goale, zgomote inexplicabile in intuneric.",
    "turn_sud":      "Turnul de sud. De aici se vede intreaga padure. O usa veche in zid pare sa duca undeva...",
    "antecamera":    "Antecamera tronului. Usa spre sala e incuiata cu un sigiliu magic.",
    "sala_tronului": "Sala tronului. Tronul gol te priveste in tacere.",
}

OBIECTE_IN_CAMERA = {
    "pivnita":    ("CHEIE",   "Iei cheia ruginita de pe jos."),
    "biblioteca": ("POTIUNE", "Iei potiunea stralucitoare de pe raft."),
}

# camera -> (obiect_necesar_pe_varf_stiva, mesaj_daca_blocat)
CONDITII_ACCES = {
    "biblioteca":    ("CHEIE",   "Usa bibliotecii e incuiata. Ai nevoie de o cheie."),
    "sala_tronului": ("POTIUNE", "Usa salii tronului e ferecata magic. Simti ca ai nevoie de potiune."),
}

CONEXIUNI = {
    "padure":        {"nord": "poarta"},
    "poarta":        {"sud": "padure",      "nord": "curte"},
    "curte":         {"sud": "poarta",      "nord": "sala_garda", "est": "turn_nord", "vest": "capela"},
    "turn_nord":     {"vest": "curte",      "sud": "pivnita"},
    "pivnita":       {"nord": "turn_nord"},
    "sala_garda":    {"sud": "curte",       "nord": "antecamera", "est": "temnita",   "vest": "biblioteca"},
    "capela":        {"est": "curte",       "nord": "biblioteca"},
    "biblioteca":    {"est": "sala_garda",  "sud": "capela"},
    "temnita":       {"vest": "sala_garda", "nord": "turn_sud"},
    "turn_sud":      {"sud": "temnita", "nord": "sala_tronului"},
    "antecamera":    {"sud": "sala_garda",  "nord": "sala_tronului"},
    "sala_tronului": {"sud": "antecamera"},
}

COMENZI_DIRECTIE = {"nord", "sud", "est", "vest"}


# ------------------------------------------------------------------ #
#  CONSTRUCTIA PDA-ULUI DIN HARTA                                     #
# ------------------------------------------------------------------ #

def construieste_pda():
    pda = PDA()
    pda.stari = list(CAMERE.keys()) + ["FINAL_BUN", "FINAL_RAU"]
    pda.alfabet_intrare = list(COMENZI_DIRECTIE) + ["ia", "examineaza"]
    pda.alfabet_stiva = ["CHEIE", "POTIUNE", STIVA_VIDA]
    pda.stare_initiala = "padure"
    pda.stari_finale = ["FINAL_BUN", "FINAL_RAU"]

    # Tranzitii de miscare
    for stare, vecini in CONEXIUNI.items():
        for directie, dest in vecini.items():
            if dest in CONDITII_ACCES:
                obiect_nec, _ = CONDITII_ACCES[dest]
                pda.tranzitii[(stare, directie, obiect_nec)] = (dest, ("NOP",))
            else:
                pda.tranzitii[(stare, directie, "*")] = (dest, ("NOP",))

    # Usa secreta: turn_sud -> sala_tronului (fara conditie pe stiva)
    # Permite FINAL_RAU daca jucatorul nu a luat potiunea
    pda.tranzitii[("turn_sud", "nord", "*")] = ("sala_tronului", ("NOP",))

    # Tranzitii de colectare (PUSH)
    # Cheia: poti lua doar daca stiva e goala (nu ai luat-o deja)
    pda.tranzitii[("pivnita", "ia", STIVA_VIDA)] = ("pivnita", ("PUSH", "CHEIE"))
    # Potiunea: poti lua doar daca ai CHEIE pe stiva (cheia nu se consuma, e dovada)
    pda.tranzitii[("biblioteca", "ia", "CHEIE")] = ("biblioteca", ("PUSH", "POTIUNE"))

    # Tranzitii spre final in sala tronului
    # Cu POTIUNE pe varf stiva -> FINAL_BUN
    pda.tranzitii[("sala_tronului", "examineaza", "POTIUNE")] = ("FINAL_BUN", ("NOP",))
    # Cu CHEIE pe varf (fara potiune) -> FINAL_RAU
    pda.tranzitii[("sala_tronului", "examineaza", "CHEIE")]   = ("FINAL_RAU", ("NOP",))
    # Fara nimic -> FINAL_RAU
    pda.tranzitii[("sala_tronului", "examineaza", STIVA_VIDA)]= ("FINAL_RAU", ("NOP",))

    pda.reset()
    return pda


# ------------------------------------------------------------------ #
#  INTERFATA JOCULUI                                                   #
# ------------------------------------------------------------------ #

def afiseaza_stare(pda, colectate):
    stare = pda.stare_curenta
    print(f"\n[ {stare.upper().replace('_', ' ')} ]")
    print(f"  {CAMERE[stare]}")

    if stare in OBIECTE_IN_CAMERA and stare not in colectate:
        obiect, _ = OBIECTE_IN_CAMERA[stare]
        print(f"  >> Observi pe jos: {obiect}")

    iesiri = CONEXIUNI.get(stare, {})
    if iesiri:
        iesiri_str = ", ".join(
            f"{d} -> {dest.replace('_', ' ')}" for d, dest in iesiri.items()
        )
        print(f"  Iesiri: {iesiri_str}")

    print(f"  Inventar (stiva): {pda.stiva_str()}")
    print()


def afiseaza_ajutor():
    print("\n  Comenzi:")
    print("    nord / sud / est / vest  — miscare")
    print("    ia                       — ia obiectul din camera curenta")
    print("    examineaza               — examineaza camera (declanseaza finalul in sala tronului)")
    print("    stiva                    — afiseaza stiva PDA")
    print("    ajutor                   — acest mesaj")
    print("    iesire                   — iesi din joc\n")


def ruleaza_joc():
    print("\n╔══════════════════════════════════════╗")
    print("║     CASTELUL UITAT — Joc PDA         ║")
    print("║     LFA — FMI UniBuc 2025/26         ║")
    print("╚══════════════════════════════════════╝\n")
    print("  Un castel parasit. O legenda spune ca cel care")
    print("  aduce potiunea magica pe tronul uitat va fi")
    print("  recunoscut drept stapanul tinutului.\n")
    print("  Scrie 'ajutor' pentru lista de comenzi.\n")

    pda = construieste_pda()
    colectate = set()

    afiseaza_stare(pda, colectate)

    while True:
        comanda = input(">> ").strip().lower()
        if not comanda:
            continue

        if comanda == "iesire":
            print("\n  Ai abandonat cautarea. Castelul ramane uitat.\n")
            break

        if comanda == "ajutor":
            afiseaza_ajutor()
            continue

        if comanda == "stiva":
            print(f"\n  Stiva PDA: {pda.stiva}")
            print(f"  Stare curenta: {pda.stare_curenta}\n")
            continue

        # Verificam blocaje de acces inainte de tranzitie
        if comanda in COMENZI_DIRECTIE:
            dest = CONEXIUNI.get(pda.stare_curenta, {}).get(comanda)
            if dest and dest in CONDITII_ACCES:
                obiect_nec, mesaj = CONDITII_ACCES[dest]
                if pda.varf() != obiect_nec:
                    print(f"\n  {mesaj}\n")
                    continue

        stare_veche = pda.stare_curenta
        succes = pda.tranziteaza(comanda)

        if not succes:
            if comanda == "ia":
                if pda.stare_curenta not in OBIECTE_IN_CAMERA:
                    print("\n  Nu exista nimic de luat aici.\n")
                elif pda.stare_curenta in colectate:
                    print("\n  Ai luat deja tot ce era aici.\n")
                elif pda.stare_curenta == "biblioteca" and pda.varf() != "CHEIE":
                    print("\n  Potiunea pare protejata. Poate ai nevoie de ceva ca sa o iei.\n")
                elif pda.stare_curenta == "pivnita" and pda.varf() != STIVA_VIDA:
                    print("\n  Ai deja obiecte in inventar.\n")
                else:
                    print("\n  Nu poti lua asta acum.\n")
            elif comanda in COMENZI_DIRECTIE:
                print(f"\n  Nu poti merge spre {comanda} de aici.\n")
            else:
                print(f"\n  Nu poti face asta acum.\n")
            continue

        # Feedback la colectare
        if comanda == "ia" and stare_veche in OBIECTE_IN_CAMERA:
            _, mesaj = OBIECTE_IN_CAMERA[stare_veche]
            print(f"\n  {mesaj}")
            colectate.add(stare_veche)

        # Finale
        if pda.stare_curenta == "FINAL_BUN":
            print("\n  ╔══════════════════════════════════════╗")
            print("  ║          FINAL BUN  ★                ║")
            print("  ╚══════════════════════════════════════╝\n")
            print("  Asezi potiunea pe tronul uitat.")
            print("  O lumina aurie umple sala. Legenda s-a implinit.")
            print("  Esti noul stapan al castelului.\n")
            print(f"  [ PDA: stare = FINAL_BUN | stiva = {pda.stiva_str()} ]\n")
            break

        elif pda.stare_curenta == "FINAL_RAU":
            print("\n  ╔══════════════════════════════════════╗")
            print("  ║          FINAL RAU  ✗                ║")
            print("  ╚══════════════════════════════════════╝\n")
            print("  Tronul ramane rece si tacut.")
            print("  Fara potiunea magica, castelul nu te recunoaste.")
            print("  Intunericul te inghite incet.\n")
            print(f"  [ PDA: stare = FINAL_RAU | stiva = {pda.stiva_str()} ]\n")
            break

        else:
            afiseaza_stare(pda, colectate)


# ------------------------------------------------------------------ #
#  MENIU PRINCIPAL                                                     #
# ------------------------------------------------------------------ #

def meniu():
    while True:
        print("\n--- Meniu ---")
        print("  1. Joaca")
        print("  2. Afiseaza definitia formala a PDA-ului")
        print("  3. Iesire")

        opt = input("\nOptiunea ta: ").strip()

        if opt == "1":
            ruleaza_joc()

        elif opt == "2":
            pda = construieste_pda()
            print(f"\n  Q (stari): {', '.join(pda.stari)}")
            print(f"  Sigma (alfabet intrare): {', '.join(pda.alfabet_intrare)}")
            print(f"  Gamma (alfabet stiva): {', '.join(pda.alfabet_stiva)}")
            print(f"  q0 (stare initiala): {pda.stare_initiala}")
            print(f"  F (stari finale): {', '.join(pda.stari_finale)}")
            print(f"\n  Delta ({len(pda.tranzitii)} tranzitii):")
            for (s, a, v), (s2, op) in sorted(pda.tranzitii.items()):
                op_str = f"PUSH({op[1]})" if op[0] == "PUSH" else op[0]
                print(f"    delta({s}, {a}, {v}) = ({s2}, {op_str})")

        elif opt == "3":
            print("\nLa revedere!\n")
            break
        else:
            print("  Optiune invalida.")


if __name__ == "__main__":
    meniu()
