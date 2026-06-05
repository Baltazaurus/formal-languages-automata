"""
NFA predefinit — recunoaste limbajul 1*01+
Adica: orice numar de 1-uri, urmat de un 0, urmat de cel putin un 1

Exemple acceptate:  01, 101, 001... nu, 1101, 10111
Exemple respinse:   0, 1, 11, 00, 10, 110

Formal:
  Q      = {q0, q1, q2}
  Sigma  = {0, 1}
  q0     = q0
  F      = {q2}
  delta:
    q0 --1--> {q0}       (ramanem in q0 pe orice 1)
    q0 --0--> {q1}       (am vazut 0-ul obligatoriu)
    q1 --1--> {q2}       (primul 1 dupa 0)
    q2 --1--> {q2}       (orice 1 in plus)
"""


class NFA:
    def __init__(self, stari, alfabet, tranzitii, start, finale):
        self.stari     = stari
        self.alfabet   = alfabet
        self.tranzitii = tranzitii   # (stare, simbol) -> set
        self.start     = start
        self.finale    = finale

    def eps_closure(self, multime):
        closure = set(multime)
        stiva   = list(multime)
        while stiva:
            s = stiva.pop()
            for dest in self.tranzitii.get((s, 'eps'), set()):
                if dest not in closure:
                    closure.add(dest)
                    stiva.append(dest)
        return frozenset(closure)

    def move(self, multime, simbol):
        rezultat = set()
        for s in multime:
            rezultat |= self.tranzitii.get((s, simbol), set())
        return rezultat

    def verifica(self, cuvant):
        curenta = self.eps_closure({self.start})
        istoric = [curenta]

        for simbol in cuvant:
            if simbol not in self.alfabet:
                return False, istoric, f"Simbol '{simbol}' invalid."
            curenta = self.eps_closure(self.move(curenta, simbol))
            istoric.append(curenta)
            if not curenta:
                return False, istoric, None

        acceptat = bool(curenta & set(self.finale))
        return acceptat, istoric, None

    def afiseaza_tabel(self):
        simboluri = self.alfabet + ['eps']
        col = max(len(s) for s in self.stari + simboluri) + 4
        sep = "-" * (col * (len(simboluri) + 1) + len(simboluri) + 1)

        print("\n  Tabel de tranzitii NFA:\n")
        header = f"  {'delta':^{col}}"
        for s in simboluri:
            header += f"| {s:^{col-1}}"
        print(header)
        print("  " + sep)

        for stare in self.stari:
            if stare == self.start and stare in self.finale:
                pre = "->*"
            elif stare == self.start:
                pre = "-> "
            elif stare in self.finale:
                pre = "  *"
            else:
                pre = "   "

            rand = f"  {pre}{stare:^{col-3}}"
            for sim in simboluri:
                dest = self.tranzitii.get((stare, sim), set())
                cell = '{' + ','.join(sorted(dest)) + '}' if dest else 'vide'
                rand += f"| {cell:^{col-1}}"
            print(rand)

        print("  " + sep)
        print("  -> = start   * = finala\n")


# ------------------------------------------------------------------ #
#  NFA PREDEFINIT: 1*01+                                              #
# ------------------------------------------------------------------ #

def construieste_nfa():
    return NFA(
        stari     = ['q0', 'q1', 'q2'],
        alfabet   = ['0', '1'],
        tranzitii = {
            ('q0', '1'): {'q0'},
            ('q0', '0'): {'q1'},
            ('q1', '1'): {'q2'},
            ('q2', '1'): {'q2'},
        },
        start  = 'q0',
        finale = ['q2'],
    )


# ------------------------------------------------------------------ #
#  BUCLA PRINCIPALA                                                    #
# ------------------------------------------------------------------ #

def ruleaza():
    nfa = construieste_nfa()

    print("\n  NFA predefinit — limbajul 1*01+")
    print("  Accepta siruri de forma: orice numar de 1-uri, un 0, cel putin un 1")
    print("  Exemple: 01  101  1101  10111\n")

    nfa.afiseaza_tabel()

    print("  Introdu cuvinte pentru verificare. (stop = iesire)\n")

    while True:
        cuvant = input("  Cuvant: ").strip()

        if cuvant.lower() == 'stop':
            break

        if cuvant == '':
            cuvant_verificat = ''
            display = 'eps'
        else:
            cuvant_verificat = cuvant
            display = cuvant

        acceptat, istoric, eroare = nfa.verifica(cuvant_verificat)

        pasi = []
        for m in istoric:
            pasi.append('{' + ','.join(sorted(m)) + '}' if m else 'vide')
        print(f"  Evolutie: {' -> '.join(pasi)}")

        if eroare:
            print(f"  Eroare:   {eroare}")

        print(f"  Rezultat: {'ACCEPTAT' if acceptat else 'RESPINS'}\n")


if __name__ == '__main__':
    ruleaza()
