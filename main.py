from dataclasses import dataclass
from drafter import *

set_website_title("Chem Calc")
set_site_information(
    author="Adam Haboussi",
    description="Used to Calculate Chem related things",
    sources="Thanks to the Drafter docs",
    planning=["Plan.pdf", "Design.pdf"],
    links=["https://github.com/Adam-Haboussi/Chem-Calc"]
)
hide_debug_information()
set_website_framed(False)

@dataclass
class Chemical:
    formula: str
    coefficient: int
    mass: float
    moles: float

@dataclass
class State:
    reaction: str
    chemicals: list[Chemical]
    actual_yield: float
    product: Chemical | None
    limiting_reactant: str
    theoretical_yield: float
    percent_yield: float
    message: str

ATOMIC_MASSES = {
    # Period 1
    "H": 1.008, "He": 4.0026,
    # Period 2
    "Li": 6.94, "Be": 9.0122, "B": 10.81, "C": 12.011, "N": 14.007,
    "O": 15.999, "F": 18.998, "Ne": 20.180,
    # Period 3
    "Na": 22.990, "Mg": 24.305, "Al": 26.982, "Si": 28.085, "P": 30.974,
    "S": 32.06, "Cl": 35.45, "Ar": 39.948,
    # Period 4
    "K": 39.098, "Ca": 40.078, "Sc": 44.956, "Ti": 47.867, "V": 50.942,
    "Cr": 51.996, "Mn": 54.938, "Fe": 55.845, "Co": 58.933, "Ni": 58.693,
    "Cu": 63.546, "Zn": 65.38, "Ga": 69.723, "Ge": 72.630, "As": 74.922,
    "Se": 78.971, "Br": 79.904, "Kr": 83.798,
    # Period 5
    "Rb": 85.468, "Sr": 87.62, "Y": 88.906, "Zr": 91.224, "Nb": 92.906,
    "Mo": 95.95, "Tc": 98.0, "Ru": 101.07, "Rh": 102.91, "Pd": 106.42,
    "Ag": 107.87, "Cd": 112.41, "In": 114.82, "Sn": 118.71, "Sb": 121.76,
    "Te": 127.60, "I": 126.90, "Xe": 131.29,
    # Period 6
    "Cs": 132.91, "Ba": 137.33, "La": 138.91, "Ce": 140.12, "Pr": 140.91,
    "Nd": 144.24, "Pm": 145.0, "Sm": 150.36, "Eu": 151.96, "Gd": 157.25,
    "Tb": 158.93, "Dy": 162.50, "Ho": 164.93, "Er": 167.26, "Tm": 168.93,
    "Yb": 173.05, "Lu": 174.97, "Hf": 178.49, "Ta": 180.95, "W": 183.84,
    "Re": 186.21, "Os": 190.23, "Ir": 192.22, "Pt": 195.08, "Au": 196.97,
    "Hg": 200.59, "Tl": 204.38, "Pb": 207.2, "Bi": 208.98, "Po": 209.0,
    "At": 210.0, "Rn": 222.0,
    # Period 7
    "Fr": 223.0, "Ra": 226.0, "Ac": 227.0, "Th": 232.04, "Pa": 231.04,
    "U": 238.03, "Np": 237.0, "Pu": 244.0, "Am": 243.0, "Cm": 247.0,
    "Bk": 247.0, "Cf": 251.0, "Es": 252.0, "Fm": 257.0, "Md": 258.0,
    "No": 259.0, "Lr": 266.0, "Rf": 267.0, "Db": 268.0, "Sg": 269.0,
    "Bh": 270.0, "Hs": 277.0, "Mt": 278.0, "Ds": 281.0, "Rg": 282.0,
    "Cn": 285.0, "Nh": 286.0, "Fl": 289.0, "Mc": 290.0, "Lv": 293.0,
    "Ts": 294.0, "Og": 294.0
}

def add_element(total: float, element: str, number: str) -> float:
    if element not in ATOMIC_MASSES:
        raise ValueError("Unknown element: " + element)
    count = int(number) if number else 1
    return total + ATOMIC_MASSES[element] * count

def get_molar_mass(formula: str) -> float:
    total_mass = 0.0
    element = ""
    number = ""

    for character in formula:
        if character.isupper():
            if element:
                total_mass = add_element(total_mass, element, number)
            element = character
            number = ""
        elif character.islower():
            element += character
        elif character.isdigit():
            number += character

    if element:
        total_mass = add_element(total_mass, element, number)

    return total_mass

def calculate_moles(chemical: Chemical) -> float:
    return chemical.mass / get_molar_mass(chemical.formula)

def update_moles(chemicals: list[Chemical]) -> None:
    for chemical in chemicals:
        chemical.moles = calculate_moles(chemical)

def find_limiting_reactant(chemicals: list[Chemical]) -> Chemical:
    limiting = chemicals[0]
    smallest_ratio = chemicals[0].moles / chemicals[0].coefficient

    for chemical in chemicals:
        ratio = chemical.moles / chemical.coefficient
        if ratio < smallest_ratio:
            smallest_ratio = ratio
            limiting = chemical

    return limiting

def calculate_theoretical_yield(limiting: Chemical, product: Chemical) -> float:
    product_moles = limiting.moles * product.coefficient / limiting.coefficient
    return product_moles * get_molar_mass(product.formula)

def calculate_percent_yield(actual: float, theoretical: float) -> float:
    if theoretical == 0:
        return 0
    return actual / theoretical * 100

def validate_input(mass: float) -> str:
    if mass <= 0:
        return "Mass must be positive."
    return ""

def parse_reactants(text: str) -> list[Chemical]:
    chemicals = []

    for line in text.splitlines():
        line = line.strip()
        if line == "":
            continue

        parts = [p.strip() for p in line.split(",")]
        if len(parts) != 3:
            raise ValueError("Each reactant needs: formula,coefficient,mass")

        formula = parts[0]
        coefficient = int(parts[1])
        mass = float(parts[2])

        if coefficient <= 0:
            raise ValueError("Coefficients must be positive.")
        error = validate_input(mass)
        if error:
            raise ValueError(error)

        chemicals.append(Chemical(formula, coefficient, mass, 0.0))

    if len(chemicals) == 0:
        raise ValueError("Please enter at least one reactant.")

    return chemicals

def find_product(reaction: str) -> Chemical:
    reaction = reaction.replace("→", "->")
    if "->" not in reaction:
        raise ValueError("Reaction must contain '->'.")

    # Use the first product listed (e.g. CO2 in "CO2 + 2H2O")
    products = reaction.split("->")[1].split("+")[0].strip()

    coefficient = 1
    formula = products
    number = ""

    for character in products:
        if character.isdigit():
            number += character
        else:
            break

    if number:
        coefficient = int(number)
        formula = products[len(number):].strip()

    return Chemical(formula, coefficient, 0.0, 0.0)

# ---------- Navigation ----------

def nav_bar() -> Div:
    return Div(
        Span(
            Link("Home", "/"),
            " | ",
            Link("Calculate", "/calculate"),
            " | ",
            Link("Examples", "/examples"),
            " | ",
            Link("Formulas", "/formulas"),
            " | ",
            Link("How to Use", "/how_to_use")
        ),
        HorizontalRule()
    )

def make_page(state: State, content: list) -> Page:
    return Page(state, [nav_bar()] + content)

# ---------- Routes ----------

@route("/")
def home(state: State) -> Page:
    return make_page(state, [
        Header("Chemistry Assistant"),
        Text("This tool helps students solve stoichiometry problems.")
    ])

@route("/calculate")
def calculate(state: State) -> Page:
    content = [Header("Stoichiometry Calculator")]

    if state.message:
        content.append(Text("Error: " + state.message))

    content += [
        Text("Balanced Reaction (e.g. 2H2 + O2 -> 2H2O)"),
        TextBox("reaction", ""),
        Text("Reactants, one per line: formula,coefficient,mass"),
        TextArea("reactants", ""),
        Text("Actual Product Mass (g)"),
        TextBox("actual_yield", ""),
        Button("Calculate", submit_calculation)
    ]
    return make_page(state, content)

@route
def submit_calculation(state: State, reaction: str, reactants: str, actual_yield: str) -> Page:
    try:
        actual = float(actual_yield)
        error = validate_input(actual)
        if error:
            raise ValueError(error)

        chemicals = parse_reactants(reactants)
        update_moles(chemicals)
        limiting = find_limiting_reactant(chemicals)
        product = find_product(reaction)
        theoretical = calculate_theoretical_yield(limiting, product)
        percent = calculate_percent_yield(actual, theoretical)
    except (ValueError, KeyError, IndexError) as e:
        state.message = str(e)
        return calculate(state)

    state.reaction = reaction
    state.chemicals = chemicals
    state.product = product
    state.actual_yield = actual
    state.limiting_reactant = limiting.formula
    state.theoretical_yield = theoretical
    state.percent_yield = percent
    state.message = ""

    return results(state)

@route("/results")
def results(state: State) -> Page:
    return make_page(state, [
        Header("Results"),
        Text("Limiting Reactant: " + state.limiting_reactant),
        Text("Theoretical Yield: " + str(round(state.theoretical_yield, 3)) + " g"),
        Text("Percent Yield: " + str(round(state.percent_yield, 2)) + "%"),
        Link("New Calculation", "/clear")
    ])

EXAMPLES = [
    {
        "name": "Water Formation",
        "reaction": "2H2 + O2 -> 2H2O",
        "reactants": ["H2,2,4.0", "O2,1,32.0"],
        "actual": "32.0",
        "answer": "Limiting reactant H2, theoretical yield about 35.74 g, percent yield about 89.5%"
    },
    {
        "name": "Methane Combustion",
        "reaction": "CH4 + 2O2 -> CO2 + 2H2O",
        "reactants": ["CH4,1,16.0", "O2,2,64.0"],
        "actual": "40.0",
        "answer": "Limiting reactant CH4, theoretical yield about 43.89 g of CO2, percent yield about 91.1%"
    },
    {
        "name": "Propane Combustion",
        "reaction": "C3H8 + 5O2 -> 3CO2 + 4H2O",
        "reactants": ["C3H8,1,10.0", "O2,5,50.0"],
        "actual": "28.0",
        "answer": "Limiting reactant C3H8, theoretical yield about 29.94 g of CO2, percent yield about 93.5%"
    },
    {
        "name": "Ammonia Synthesis (Haber Process)",
        "reaction": "N2 + 3H2 -> 2NH3",
        "reactants": ["N2,1,28.0", "H2,3,6.0"],
        "actual": "30.0",
        "answer": "Limiting reactant H2, theoretical yield about 33.79 g of NH3, percent yield about 88.8%"
    },
    {
        "name": "Salt Formation",
        "reaction": "2Na + Cl2 -> 2NaCl",
        "reactants": ["Na,2,10.0", "Cl2,1,20.0"],
        "actual": "22.0",
        "answer": "Limiting reactant Na, theoretical yield about 25.42 g of NaCl, percent yield about 86.5%"
    },
    {
        "name": "Acid-Base Neutralization",
        "reaction": "NaOH + HCl -> NaCl + H2O",
        "reactants": ["NaOH,1,10.0", "HCl,1,10.0"],
        "actual": "12.0",
        "answer": "Limiting reactant NaOH, theoretical yield about 14.61 g of NaCl, percent yield about 82.1%"
    },
]

def example_section(example: dict) -> list:
    items = [
        Header(example["name"], 2),
        Text("Reaction: " + example["reaction"]),
        Text("Reactants (enter one per line as formula,coefficient,mass):")
    ]
    for reactant in example["reactants"]:
        items.append(Text("• " + reactant))
    items.append(Text("Actual product mass (g): " + example["actual"]))
    items.append(Text("Expected result: " + example["answer"]))
    items.append(HorizontalRule())
    return items

@route("/examples")
def examples(state: State) -> Page:
    content = [
        Header("Examples"),
        Text("Copy any example into the Calculate page to try it out. See the How to Use page for tips."),
        HorizontalRule()
    ]

    for example in EXAMPLES:
        content += example_section(example)

    return make_page(state, content)

@route("/formulas")
def formulas(state: State) -> Page:
    return make_page(state, [
        Header("Formulas"),
        Text("These are all the formulas this calculator uses, in the order it uses them."),

        Header("1. Molar Mass", 2),
        Text("Molar Mass (g/mol) = sum of (atomic mass x number of atoms) for every element in the formula"),
        Text("Example: H2O = 2(1.008) + 15.999 = 18.015 g/mol"),

        Header("2. Moles", 2),
        Text("Moles = mass (g) / molar mass (g/mol)"),
        Text("Example: 4.0 g of H2 = 4.0 / 2.016 = 1.984 mol"),

        Header("3. Mole Ratio", 2),
        Text("Mole Ratio = moles of reactant / coefficient of reactant"),
        Text("The coefficient comes from the balanced equation."),

        Header("4. Limiting Reactant", 2),
        Text("The limiting reactant is the reactant with the smallest mole ratio."),
        Text("It runs out first, so it decides how much product can form."),

        Header("5. Theoretical Yield", 2),
        Text("Moles of product = moles of limiting reactant x (product coefficient / limiting coefficient)"),
        Text("Theoretical Yield (g) = moles of product x molar mass of product"),

        Header("6. Percent Yield", 2),
        Text("Percent Yield = (actual yield / theoretical yield) x 100"),
        Text("Actual yield is the mass you really collected. Theoretical yield is the most you could get.")
    ])

@route("/how_to_use")
def how_to_use(state: State) -> Page:
    return make_page(state, [
        Header("How to Use"),
        Text("This calculator finds the limiting reactant, theoretical yield, and percent yield for a reaction. It supports all 118 elements of the periodic table."),

        Header("Steps", 2),
        Text("1. Go to the Calculate page."),
        Text("2. Type the balanced reaction, for example 2H2 + O2 -> 2H2O."),
        Text("3. Enter each reactant on its own line as formula,coefficient,mass. For example: H2,2,4.0"),
        Text("4. Enter the actual mass of product you collected, in grams."),
        Text("5. Press Calculate to see the results."),
        Text("6. Press New Calculation on the results page to start over."),

        Header("Tips", 2),
        Text("• Formulas are case-sensitive: Co is cobalt, CO is carbon monoxide."),
        Text("• Put the coefficients from the balanced equation in the reactant lines."),
        Text("• Only the first product listed is used for the yield calculation."),
        Text("• Parentheses like Ca(OH)2 are not supported yet."),
        Text("• Masses and coefficients must be positive numbers."),

        Header("More Help", 2),
        Text("Check the Examples page for reactions you can copy in, and the Formulas page to see how each result is calculated."),
        Text("Built using Python and Drafter.")
    ])

@route("/clear")
def clear(state: State) -> Page:
    state.reaction = ""
    state.chemicals = []
    state.product = None
    state.actual_yield = 0
    state.limiting_reactant = ""
    state.theoretical_yield = 0
    state.percent_yield = 0
    state.message = ""
    return calculate(state)

if __name__ == "__main__":
    initial_state = State(
        reaction="",
        chemicals=[],
        product=None,
        actual_yield=0,
        limiting_reactant="",
        theoretical_yield=0,
        percent_yield=0,
        message=""
    )

    start_server(initial_state)
