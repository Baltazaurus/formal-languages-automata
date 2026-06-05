# Formal Languages & Automata

A collection of implementations for core concepts in Formal Languages and Automata Theory, built as part of the CS112 course at the Faculty of Computer Science, University of Bucharest.

---

## Projects

### DFA — Deterministic Finite Automaton
A DFA engine loaded from a JSON world file, paired with a text-based adventure game set in a medieval castle. The DFA validates every move the player makes.

- World map and automaton defined in `lume.json`
- Validates sequences of moves (north, south, east, west)
- Displays the transition table and formal definition
- Good/bad ending depending on the player's path

**Run:** `python3 dfa_joc.py`

---

### NFA — Nondeterministic Finite Automaton
A predefined NFA that recognizes the language `1*01+` (any number of 1s, followed by a 0, followed by at least one 1). Shows the full set evolution at each step.

- Hardcoded states and transitions
- Displays active state sets at every transition
- Accepts a word as input and returns ACCEPTED / REJECTED

**Run:** `python3 nfa.py`

---

### PDA — Pushdown Automaton + Text Game
A Pushdown Automaton used as the engine for a medieval text-based adventure. The stack acts as the player's inventory — PUSH when picking up items, stack contents determine the ending.

- 12 rooms as PDA states
- Stack = inventory (KEY, POTION)
- Good ending requires POTION on the stack upon reaching the throne room

**Run:** `python3 pda.py`

---

### Grammars — ELIZA-style Chatbot
A formal grammar implemented as a pattern-matching chatbot with a sarcastic personality. Each rule is a production: the pattern is the recognition side, the responses are the generation side.

- Priority-based rule selection
- Pronoun transformation (rewriting system)
- Short-term memory for fallback responses

**Run:** `python3 gramatica.py`

---

## File Structure

```
.
├── dfa_joc.py       # DFA engine + medieval text game
├── lume.json        # World map and DFA definition
├── nfa.py           # NFA for language 1*01+
├── pda.py           # PDA engine + text game
├── gramatica.py     # Grammar-based sarcastic chatbot
└── README.md
```

---

## Tech Stack

- **Language:** Python 3
- **No external dependencies**
- **Theoretical basis:** Sipser — *Introduction to the Theory of Computation* (3rd ed.)

---

## Author

**Baltazaurus — FMI UniBuc**
