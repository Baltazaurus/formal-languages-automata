import json


class DFA:
    def __init__(self):
        self.states      = []
        self.alphabet    = []
        self.start       = ""
        self.accept      = []
        self.transitions = {}
        self.current     = ""

    @classmethod
    def din_json(cls, date_dfa):
        dfa = cls()
        dfa.states   = date_dfa["states"]
        dfa.alphabet = date_dfa["alphabet"]
        dfa.start    = date_dfa["start"]
        dfa.accept   = date_dfa["accept"]
        for t in date_dfa["transitions"]:
            dfa.transitions[(t["from"], t["input"])] = t["to"]
        dfa.current = dfa.start
        return dfa

    def reset(self):
        self.current = self.start

    def tranziteaza(self, simbol):
        cheie = (self.current, simbol)
        if cheie not in self.transitions:
            return False
        self.current = self.transitions[cheie]
        return True

    def in_stare_finala(self):
        return self.current in self.accept

    def tranzitii_disponibile(self):
        return {
            simbol: dest
            for (stare, simbol), dest in self.transitions.items()
            if stare == self.current
        }

    def valideaza_secventa(self, secventa):
        self.reset()
        traseu = [self.current]
        for simbol in secventa:
            if simbol not in self.alphabet:
                return False, traseu, f"Simbol '{simbol}' nu e in alfabet."
            if not self.tranziteaza(simbol):
                return False, traseu, f"Nu exista tranzitie din '{traseu[-1]}' pe '{simbol}'."
            traseu.append(self.current)
        return self.in_stare_finala(), traseu, None

    def afiseaza_tabel(self):
        col = max(len(s) for s in self.states + self.alphabet) + 2
        linie = "-" * (col * (len(self.alphabet) + 1) + len(self.alphabet) + 1)
        print("\n  Tabel de tranzitii DFA:\n")
        header = f"  {'δ':^{col}}"
        for a in self.alphabet:
            header += f"| {a:^{col - 1}}"
        print(header)
        print("  " + linie)
        for s in self.states:
            if s == self.start and s in self.accept:
                pre = "→*"
            elif s == self.start:
                pre = "→ "
            elif s in self.accept:
                pre = " *"
            else:
                pre = "  "
            rand = f"  {pre}{s:^{col - 2}}"
            for a in self.alphabet:
                dest = self.transitions.get((s, a), "—")
                rand += f"| {dest:^{col - 1}}"
            print(rand)
        print("  " + linie)
        print("  → = start   * = acceptoare\n")


def incarca_lume(cale_json):
    with open(cale_json, "r", encoding="utf-8") as f:
        date = json.load(f)
    dfa    = DFA.din_json(date["dfa"])
    camere = date["camere"]
    meta   = {"titlu": date.get("titlu", "Joc"), "descriere": date.get("descriere", "")}
    return dfa, camere, meta


def afiseaza_harta(camera_curenta):
    def b(cam, label):
        return f'[>{label}<]' if cam == camera_curenta else f'[ {label} ]'

    linii = [
        f'  {b("biblioteca","BIBLIO ")}----{b("sala_garda","GARDA  ")}----{b("temnita","TEMNITA")}',
        f'        |                   |                   |         ',
        f'  {b("capela","CAPELA ")}    {b("antecamera","ANTECAM")}    {b("turn_sud","TRN.SUD")}',
        f'        |                   |                   |         ',
        f'  {b("curte","CURTE  ")}    {b("sala_tronului"," TRON  ")} <--+         ',
        f'      /     \\',
        f'  {b("poarta","POARTA ")}  {b("turn_nord","TRN.NRD")}',
        f'      |           |         ',
        f'  {b("padure","PADURE ")}  {b("pivnita","PIVNITA")}',
    ]

    print()
    for linie in linii:
        print(linie)
    print()
    print(f'  Pozitie curenta: {camera_curenta.replace("_", " ").upper()}')
    print(f'  [>CAMERA<] = tu    [ CAMERA ] = neexplorata')
    print()


def afiseaza_camera(camera_id, camere, inventar, colectate):
    camera = camere[camera_id]
    print(f"\n  [ {camera_id.upper().replace('_', ' ')} ]")
    print(f"  {camera['descriere']}")
    if camera["obiect"] and camera_id not in colectate:
        print(f"  >> Observi: {camera['obiect']}")
    print(f"  Inventar: {inventar if inventar else ['(gol)']}")
    print()


def ruleaza_joc(cale_json="lume.json"):
    dfa, camere, meta = incarca_lume(cale_json)

    print(f"\n  {meta['titlu'].upper()}")
    print(f"  {meta['descriere']}\n")
    print("  Comenzi: nord/sud/est/vest | ia | examineaza | inventar | stop")
    print("           harta = afiseaza harta castelului oricand\n")

    inventar        = []
    colectate       = set()
    istoric_miscari = []

    dfa.reset()
    afiseaza_camera(dfa.current, camere, inventar, colectate)

    while True:
        comanda = input(">> ").strip().lower()

        if not comanda:
            continue

        if comanda == "stop":
            print("\n  Ai parasit castelul. Legenda ramane neimplinita.\n")
            break

        if comanda == "inventar":
            print(f"\n  Inventar: {inventar if inventar else ['(gol)']}")
            print(f"  Stare DFA: {dfa.current}\n")
            continue

        if comanda == "harta":
            afiseaza_harta(dfa.current)
            continue

        if comanda in dfa.alphabet:
            dest_id = dfa.transitions.get((dfa.current, comanda))
            if dest_id:
                cerinta = camere[dest_id].get("cerinta_acces")
                if cerinta and cerinta not in inventar:
                    print(f"\n  Acces blocat. Ai nevoie de: {cerinta}\n")
                    continue

            stare_anterioara = dfa.current
            if not dfa.tranziteaza(comanda):
                print(f"\n  Nu poti merge spre {comanda} de aici.\n")
                continue

            istoric_miscari.append(comanda)
            afiseaza_camera(dfa.current, camere, inventar, colectate)

            if dfa.in_stare_finala():
                if "POTIUNE" in inventar:
                    print("  ╔══════════════════════════════════════╗")
                    print("  ║          FINAL BUN  ★                ║")
                    print("  ╚══════════════════════════════════════╝\n")
                    print("  Asezi potiunea pe tronul uitat.")
                    print("  O lumina aurie umple sala. Esti noul stapan.\n")
                else:
                    print("  ╔══════════════════════════════════════╗")
                    print("  ║          FINAL RAU  ✗                ║")
                    print("  ╚══════════════════════════════════════╝\n")
                    print("  Tronul ramane rece. Fara potiune, castelul nu te recunoaste.\n")

                print(f"  Miscari: {' → '.join(istoric_miscari)}")
                print(f"  Stare finala DFA: {dfa.current}\n")
                break

        elif comanda == "ia":
            camera = camere[dfa.current]
            obiect = camera.get("obiect")
            if not obiect:
                print("\n  Nu exista nimic de luat aici.\n")
            elif dfa.current in colectate:
                print("\n  Ai luat deja obiectul din aceasta camera.\n")
            elif obiect == "POTIUNE" and "CHEIE" not in inventar:
                print("\n  Potiunea pare protejata. Ai nevoie de ceva ca sa o iei.\n")
            else:
                inventar.append(obiect)
                colectate.add(dfa.current)
                print(f"\n  {camera['mesaj_obiect']}")
                print(f"  Inventar: {inventar}\n")

        elif comanda == "examineaza":
            camera = camere[dfa.current]
            print(f"\n  {camera['descriere']}")
            for directie, dest in dfa.tranzitii_disponibile().items():
                print(f"    {directie:5} → {dest.replace('_', ' ')}")
            print()

        else:
            print(f"\n  Comanda necunoscuta: '{comanda}'\n")


def meniu():
    while True:
        print("\n--- Meniu ---")
        print("  1. Joaca")
        print("  2. Afiseaza DFA-ul")
        print("  3. Valideaza o secventa de miscari")
        print("  4. Iesire")

        opt = input("\nOptiunea ta: ").strip()

        if opt == "1":
            ruleaza_joc("lume.json")

        elif opt == "2":
            dfa, _, meta = incarca_lume("lume.json")
            print(f"\n  Q  : {', '.join(dfa.states)}")
            print(f"  Σ  : {', '.join(dfa.alphabet)}")
            print(f"  q0 : {dfa.start}")
            print(f"  F  : {', '.join(dfa.accept)}")
            dfa.afiseaza_tabel()

        elif opt == "3":
            dfa, _, _ = incarca_lume("lume.json")
            raw = input("\n  Secventa (ex: nord nord est sud): ").strip().lower()
            secventa = raw.split()
            acceptat, traseu, eroare = dfa.valideaza_secventa(secventa)
            print(f"\n  Traseu: {' → '.join(traseu)}")
            if eroare:
                print(f"  Eroare: {eroare}")
            print(f"  Rezultat: {'ACCEPTAT ✓' if acceptat else 'RESPINS ✗'}\n")

        elif opt == "4":
            print("\nLa revedere!\n")
            break

        else:
            print("  Optiune invalida.")


if __name__ == "__main__":
    meniu()
