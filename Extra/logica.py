"""
logica.py — Utilidades para trabajar lógica formal en Python.

Módulo de apoyo para el curso. Se organiza en cuatro bloques:

    1. Conectivas lógicas          (no, y, o, implica, sii, xor, nand, nor)
    2. Tablas de verdad            (tabla_verdad, clasificar, equivalentes, ...)
    3. Compuertas lógicas          (Compuerta, Circuito, a_nand)
    4. Cuantificadores y modelos   (para_todo, existe, existe_unico, Modelo)

Diseño: una fórmula proposicional se representa como una *función de Python*
que recibe booleanos y devuelve un booleano.

    >>> f = lambda p, q: implica(p, q)
    >>> es_tautologia(f)
    False

Los nombres de los parámetros de la función son los nombres de las variables
proposicionales, así que `lambda p, q: ...` tiene variables p y q, en ese orden.
"""

from __future__ import annotations

import inspect
from itertools import product
from typing import Callable, Iterable, Sequence

__all__ = [
    "no", "y", "o", "implica", "sii", "xor", "nand", "nor",
    "variables", "asignaciones", "evaluar", "tabla_verdad", "imprimir_tabla",
    "clasificar", "es_tautologia", "es_contradiccion", "es_contingencia",
    "equivalentes", "es_valido", "contraejemplos", "es_satisfacible",
    "Compuerta", "Circuito", "a_nand",
    "NOT", "AND", "OR", "NAND", "NOR", "XOR",
    "para_todo", "existe", "existe_unico", "para_todo_par", "existe_par",
    "Modelo", "contramodelo", "vale_en_todos_los_modelos",
]


# ---------------------------------------------------------------------------
# 1. Conectivas lógicas
# ---------------------------------------------------------------------------
# Python ya tiene `not`, `and`, `or`, pero `and`/`or` son operadores de
# cortocircuito y no son funciones: no se pueden pasar como argumento ni
# mapear sobre una lista. Definirlas explícitamente también obliga a pensar
# en su tabla de verdad, que es justo el punto del ejercicio.

def no(p: bool) -> bool:
    """Negación: ¬p"""
    return not p


def y(p: bool, q: bool) -> bool:
    """Conjunción: p ∧ q"""
    return p and q


def o(p: bool, q: bool) -> bool:
    """Disyunción inclusiva: p ∨ q"""
    return p or q


def implica(p: bool, q: bool) -> bool:
    """Condicional material: p → q, equivalente a ¬p ∨ q.

    Ojo con el caso p=False: el condicional es VERDADERO siempre que el
    antecedente sea falso ("falso implica cualquier cosa").
    """
    return (not p) or q


def sii(p: bool, q: bool) -> bool:
    """Bicondicional: p ↔ q"""
    return p == q


def xor(p: bool, q: bool) -> bool:
    """Disyunción exclusiva: p ⊕ q"""
    return p != q


def nand(p: bool, q: bool) -> bool:
    """Negación de la conjunción: ¬(p ∧ q). Conectiva funcionalmente completa."""
    return not (p and q)


def nor(p: bool, q: bool) -> bool:
    """Negación de la disyunción: ¬(p ∨ q). También funcionalmente completa."""
    return not (p or q)


# ---------------------------------------------------------------------------
# 2. Tablas de verdad
# ---------------------------------------------------------------------------

def variables(f: Callable) -> list[str]:
    """Devuelve los nombres de las variables proposicionales de `f`.

    >>> variables(lambda p, q: y(p, q))
    ['p', 'q']
    """
    return list(inspect.signature(f).parameters)


def asignaciones(n: int) -> list[tuple[bool, ...]]:
    """Todas las 2**n asignaciones de verdad para n variables.

    Se listan con V antes que F (orden descendente), que es la convención
    habitual en los libros de texto.

    >>> asignaciones(2)
    [(True, True), (True, False), (False, True), (False, False)]
    """
    return list(product([True, False], repeat=n))


def evaluar(f: Callable, asignacion: Sequence[bool]) -> bool:
    """Evalúa la fórmula `f` bajo una asignación concreta."""
    return bool(f(*asignacion))


def tabla_verdad(f: Callable) -> list[tuple[tuple[bool, ...], bool]]:
    """Tabla de verdad de `f` como lista de pares (asignación, valor)."""
    n = len(variables(f))
    return [(a, evaluar(f, a)) for a in asignaciones(n)]


def _simbolo(b: bool) -> str:
    return "V" if b else "F"


def imprimir_tabla(f: Callable, nombre: str = "φ") -> None:
    """Imprime la tabla de verdad de `f` en formato legible.

    >>> imprimir_tabla(lambda p, q: implica(p, q), "p → q")
    p | q | p → q
    --+---+------
    V | V |   V
    V | F |   F
    F | V |   V
    F | F |   V
    """
    vs = variables(f)
    tabla = tabla_verdad(f)

    anchos = [max(len(v), 1) for v in vs]
    encabezado = " | ".join(v.ljust(w) for v, w in zip(vs, anchos)) + " | " + nombre
    separador = "-+-".join("-" * w for w in anchos) + "-+-" + "-" * len(nombre)
    print(encabezado)
    print(separador)
    for asignacion, valor in tabla:
        celdas = " | ".join(_simbolo(b).ljust(w) for b, w in zip(asignacion, anchos))
        print(f"{celdas} | {_simbolo(valor).center(len(nombre))}")


def clasificar(f: Callable) -> str:
    """Clasifica `f` como 'tautología', 'contradicción' o 'contingencia'."""
    valores = [v for _, v in tabla_verdad(f)]
    if all(valores):
        return "tautología"
    if not any(valores):
        return "contradicción"
    return "contingencia"


def es_tautologia(f: Callable) -> bool:
    """¿`f` es verdadera bajo TODA asignación?"""
    return all(v for _, v in tabla_verdad(f))


def es_contradiccion(f: Callable) -> bool:
    """¿`f` es falsa bajo TODA asignación?"""
    return not any(v for _, v in tabla_verdad(f))


def es_contingencia(f: Callable) -> bool:
    """¿`f` es verdadera en algunas asignaciones y falsa en otras?"""
    return not es_tautologia(f) and not es_contradiccion(f)


def es_satisfacible(f: Callable) -> bool:
    """¿Existe al menos una asignación que hace verdadera a `f`?"""
    return any(v for _, v in tabla_verdad(f))


def equivalentes(f: Callable, g: Callable) -> bool:
    """¿`f` y `g` son lógicamente equivalentes (f ≡ g)?

    Requiere que ambas tengan la misma lista de variables, en el mismo orden.
    """
    if variables(f) != variables(g):
        raise ValueError(
            f"Las fórmulas usan variables distintas: {variables(f)} vs {variables(g)}"
        )
    return all(evaluar(f, a) == evaluar(g, a) for a in asignaciones(len(variables(f))))


def es_valido(premisas: Iterable[Callable], conclusion: Callable) -> bool:
    """¿El argumento `premisas ⊨ conclusion` es válido?

    Válido = no hay ninguna asignación que haga verdaderas a todas las
    premisas y falsa a la conclusión.

    Todas las fórmulas deben declarar las MISMAS variables en el mismo orden.
    """
    premisas = list(premisas)
    return contraejemplos(premisas, conclusion) == []


def contraejemplos(
    premisas: Iterable[Callable], conclusion: Callable
) -> list[dict[str, bool]]:
    """Asignaciones que refutan el argumento (premisas verdaderas, conclusión falsa).

    Lista vacía ⇔ el argumento es válido.
    """
    premisas = list(premisas)
    vs = variables(conclusion)
    for p in premisas:
        if variables(p) != vs:
            raise ValueError(
                f"Todas las fórmulas deben usar {vs}; encontré {variables(p)}"
            )
    malos = []
    for a in asignaciones(len(vs)):
        if all(evaluar(p, a) for p in premisas) and not evaluar(conclusion, a):
            malos.append(dict(zip(vs, a)))
    return malos


# ---------------------------------------------------------------------------
# 3. Compuertas lógicas
# ---------------------------------------------------------------------------

class Compuerta:
    """Una compuerta lógica: nombre, aridad y función booleana asociada."""

    def __init__(self, nombre: str, funcion: Callable, simbolo: str = ""):
        self.nombre = nombre
        self.funcion = funcion
        self.simbolo = simbolo or nombre

    def __call__(self, *entradas: bool) -> bool:
        return bool(self.funcion(*entradas))

    def __repr__(self) -> str:
        return f"Compuerta({self.nombre!r})"


NOT = Compuerta("NOT", no, "¬")
AND = Compuerta("AND", y, "∧")
OR = Compuerta("OR", o, "∨")
NAND = Compuerta("NAND", nand, "↑")
NOR = Compuerta("NOR", nor, "↓")
XOR = Compuerta("XOR", xor, "⊕")


class Circuito:
    """Circuito combinacional descrito como una lista de asignaciones.

    Se construye nombrando entradas y luego agregando compuertas que leen
    señales ya definidas:

        c = Circuito(["A", "B"])
        c.agregar("s1", NAND, "A", "B")
        c.agregar("S", NAND, "s1", "s1")   # NOT(s1)
        c.salidas("S")
        c.tabla()
    """

    def __init__(self, entradas: Sequence[str]):
        self.entradas = list(entradas)
        self.pasos: list[tuple[str, Compuerta, tuple[str, ...]]] = []
        self._salidas: list[str] = []

    def agregar(self, destino: str, compuerta: Compuerta, *fuentes: str) -> "Circuito":
        conocidas = set(self.entradas) | {d for d, _, _ in self.pasos}
        for s in fuentes:
            if s not in conocidas:
                raise ValueError(f"señal desconocida: {s!r}")
        self.pasos.append((destino, compuerta, fuentes))
        return self

    def salidas(self, *nombres: str) -> "Circuito":
        self._salidas = list(nombres)
        return self

    def simular(self, **valores: bool) -> dict[str, bool]:
        """Propaga los valores de entrada por el circuito."""
        señales = {e: bool(valores[e]) for e in self.entradas}
        for destino, compuerta, fuentes in self.pasos:
            señales[destino] = compuerta(*(señales[s] for s in fuentes))
        return señales

    @property
    def num_compuertas(self) -> int:
        return len(self.pasos)

    def tabla(self) -> None:
        """Imprime la tabla de verdad del circuito."""
        salidas = self._salidas or [self.pasos[-1][0]]
        cols = self.entradas + salidas
        print(" | ".join(cols))
        print("-+-".join("-" * len(c) for c in cols))
        for a in asignaciones(len(self.entradas)):
            señales = self.simular(**dict(zip(self.entradas, a)))
            fila = [_simbolo(señales[c]).center(len(c)) for c in cols]
            print(" | ".join(fila))

    def netlist(self) -> str:
        """Descripción textual del circuito, útil para revisar la conexión."""
        lineas = [f"entradas: {', '.join(self.entradas)}"]
        for destino, compuerta, fuentes in self.pasos:
            lineas.append(f"  {destino} = {compuerta.nombre}({', '.join(fuentes)})")
        lineas.append(f"salidas: {', '.join(self._salidas or [self.pasos[-1][0]])}")
        return "\n".join(lineas)


def a_nand(f: Callable) -> Circuito:
    """Construye un circuito SOLO con NAND equivalente a `f`.

    Estrategia: forma normal disyuntiva sobre las filas verdaderas de la
    tabla de verdad, y luego De Morgan para dejar todo en NAND.
    Es correcta pero deliberadamente ingenua: no minimiza.
    """
    vs = variables(f)
    c = Circuito(vs)
    inv = {}
    for v in vs:
        inv[v] = f"n_{v}"
        c.agregar(inv[v], NAND, v, v)  # NOT v

    minterminos = [a for a, val in tabla_verdad(f) if val]
    if not minterminos:  # contradicción: salida constante 0
        c.agregar("t", NAND, vs[0], vs[0])
        c.agregar("S", NAND, vs[0], "t").salidas("S")  # NAND(v, ¬v) = 1 → negar
        c.agregar("S0", NAND, "S", "S").salidas("S0")
        return c

    términos = []
    for i, a in enumerate(minterminos):
        literales = [v if b else inv[v] for v, b in zip(vs, a)]
        # AND de n literales usando NAND: NAND encadenado + negación final
        actual = literales[0]
        for j, lit in enumerate(literales[1:], start=1):
            crudo, limpio = f"m{i}_{j}x", f"m{i}_{j}"
            c.agregar(crudo, NAND, actual, lit)
            c.agregar(limpio, NAND, crudo, crudo)  # NOT → recupera el AND
            actual = limpio
        términos.append(actual)

    # OR de los términos: a ∨ b = NAND(¬a, ¬b)
    actual = términos[0]
    for i, t in enumerate(términos[1:], start=1):
        na, nb = f"or{i}_a", f"or{i}_b"
        c.agregar(na, NAND, actual, actual)
        c.agregar(nb, NAND, t, t)
        c.agregar(f"or{i}", NAND, na, nb)
        actual = f"or{i}"

    c.agregar("S", NAND, actual, actual)
    c.agregar("SALIDA", NAND, "S", "S").salidas("SALIDA")
    return c


# ---------------------------------------------------------------------------
# 4. Cuantificadores y modelos
# ---------------------------------------------------------------------------
# En un dominio FINITO, ∀ es una conjunción larga y ∃ una disyunción larga.
# Por eso `all` y `any` de Python son literalmente los cuantificadores.

def para_todo(dominio: Iterable, P: Callable[..., bool]) -> bool:
    """∀x ∈ D : P(x)

    Nota: sobre el dominio vacío devuelve True (verdad vacua), igual que ∀.
    """
    return all(P(x) for x in dominio)


def existe(dominio: Iterable, P: Callable[..., bool]) -> bool:
    """∃x ∈ D : P(x). Sobre el dominio vacío devuelve False."""
    return any(P(x) for x in dominio)


def existe_unico(dominio: Iterable, P: Callable[..., bool]) -> bool:
    """∃!x ∈ D : P(x)"""
    return sum(1 for x in dominio if P(x)) == 1


def para_todo_par(dominio: Iterable, R: Callable[[object, object], bool]) -> bool:
    """∀x ∀y : R(x, y)"""
    dominio = list(dominio)
    return all(R(x, y) for x in dominio for y in dominio)


def existe_par(dominio: Iterable, R: Callable[[object, object], bool]) -> bool:
    """∃x ∃y : R(x, y)"""
    dominio = list(dominio)
    return any(R(x, y) for x in dominio for y in dominio)


class Modelo:
    """Una interpretación (estructura) para el cálculo de predicados.

        M = Modelo(dominio=[1, 2, 3],
                   predicados={"Par": lambda x: x % 2 == 0},
                   constantes={"a": 1})
        M.evaluar(lambda D, P, c: para_todo(D, lambda x: P["Par"](x)))
    """

    def __init__(self, dominio: Iterable, predicados: dict, constantes: dict | None = None):
        self.dominio = list(dominio)
        self.predicados = dict(predicados)
        self.constantes = dict(constantes or {})

    def evaluar(self, formula: Callable) -> bool:
        """`formula` recibe (dominio, predicados, constantes) y devuelve bool."""
        return bool(formula(self.dominio, self.predicados, self.constantes))

    def __repr__(self) -> str:
        return f"Modelo(dominio={self.dominio}, predicados={list(self.predicados)})"


def contramodelo(formula: Callable, modelos: Iterable[Modelo]) -> Modelo | None:
    """Primer modelo de la lista donde `formula` es FALSA, o None si no hay."""
    for M in modelos:
        if not M.evaluar(formula):
            return M
    return None


def vale_en_todos_los_modelos(formula: Callable, modelos: Iterable[Modelo]) -> bool:
    """¿`formula` es verdadera en todos los modelos dados?

    ADVERTENCIA CONCEPTUAL: esto NO demuestra validez lógica. La validez en
    el cálculo de predicados cuantifica sobre TODOS los modelos posibles
    (infinitos), y es un problema indecidible (Church–Turing, 1936). Probar
    una colección finita de modelos solo sirve para BUSCAR CONTRAEJEMPLOS.
    """
    return all(M.evaluar(formula) for M in modelos)


if __name__ == "__main__":
    print("Tabla de p → q:\n")
    imprimir_tabla(lambda p, q: implica(p, q), "p → q")
    print("\nLey de De Morgan:",
          equivalentes(lambda p, q: no(y(p, q)),
                       lambda p, q: o(no(p), no(q))))
