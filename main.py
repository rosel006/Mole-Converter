from drafter import *
from dataclasses import dataclass, field




# DATA CLASSES

@dataclass
class Conversion:
    element_name: str
    mass_grams: float
    molar_mass: float
    moles: float
    show_steps: bool


@dataclass
class State:
    conversions: list[Conversion] = field(default_factory=list)
    total_conversions: int = 0
    last_element: str = ""
    show_steps: bool = True


# HELPER FUNCTIONS

def calculate_moles(mass_grams: float, molar_mass: float) -> float:
    """Calculate moles using mass divided by molar mass."""
    return mass_grams / molar_mass


def is_positive_number(value: str) -> bool:
    """Check whether a string contains a positive number."""
    if not value:
        return False

    if not value.replace(".", "", 1).isdigit():
        return False

    return float(value) > 0


# ROUTE 1: HOME PAGE

@route
def index(state: State) -> Page:
    return Page(
        state,
        [
            Header("MoleMate"),
            Text("Convert element measurements from grams to moles."),
            LineBreak(),
            bold(
                Text(
                    "Formula: Moles = Mass (g) / Molar Mass (g/mol)",
                    style_font_size="20px"
                )
            ),
            LineBreak(),
            "Last element converted: " + state.last_element,
            "Total conversions: " + str(state.total_conversions),
            Button("Start a Conversion", "conversion_form"),
            Button("View Conversion History", "history"),
            Button("About MoleMate", "about"),
            Button("Toggle Calculation Steps", "toggle_steps"),
        ],
    )


# ROUTE 2: CONVERSION FORM

@route
def conversion_form(state: State) -> Page:
    return Page(
        state,
        [
            Header("New Conversion"),
            "Enter the element and its measurements.",
            "Element name:",
            TextBox("element_name", ""),
            "Mass in grams:",
            TextBox("mass_grams", ""),
            "Molar mass in g/mol:",
            TextBox("molar_mass", ""),
            "Show calculation steps?",
            SelectBox("show_steps_choice", ["Yes", "No"], "Yes"),
            Button("Calculate Moles", "save_conversion"),
            Button("Back to Home", "index"),
        ],
    )


# ROUTE 3: SAVE A CONVERSION

@route
def save_conversion(
    state: State,
    element_name: str,
    mass_grams: str,
    molar_mass: str,
    show_steps_choice: str,
) -> Page:

    if not element_name.strip():
        return Page(
            state,
            [
                Header("Input Error"),
                "Please enter an element name.",
                Button("Try Again", "conversion_form"),
            ],
        )

    if not is_positive_number(mass_grams):
        return Page(
            state,
            [
                Header("Input Error"),
                "Mass must be a positive number.",
                Button("Try Again", "conversion_form"),
            ],
        )

    if not is_positive_number(molar_mass):
        return Page(
            state,
            [
                Header("Input Error"),
                "Molar mass must be a positive number.",
                Button("Try Again", "conversion_form"),
            ],
        )

    mass = float(mass_grams)
    molar_mass_value = float(molar_mass)

    moles = calculate_moles(mass, molar_mass_value)

    show_steps = show_steps_choice == "Yes"
    state.show_steps = show_steps

    new_conversion = Conversion(
        element_name.strip(),
        mass,
        molar_mass_value,
        moles,
        show_steps,
    )

    state.conversions.append(new_conversion)
    state.total_conversions += 1
    state.last_element = element_name.strip()

    return Page(
        state,
        [
            Header("Conversion Complete!"),
            "Element: " + element_name,
            "Moles: " + str(round(moles, 4)),
            Button("View Details", "conversion_details",
                   [Argument("index", len(state.conversions) - 1)]),
            Button("Make Another Conversion", "conversion_form"),
            Button("Back to Home", "index"),
        ],
    )


# ROUTE 4: CONVERSION DETAILS

@route
def conversion_details(state: State, index: int) -> Page:

    if index < 0 or index >= len(state.conversions):
        return Page(
            state,
            [
                Header("Conversion Not Found"),
                "That conversion does not exist.",
                Button("View History", "history"),
            ],
        )

    conversion = state.conversions[index]

    content = [
        Header("Conversion Details"),
        "Element: " + conversion.element_name,
        "Mass: " + str(conversion.mass_grams) + " g",
        "Molar mass: " + str(conversion.molar_mass) + " g/mol",
        "Moles: " + str(round(conversion.moles, 4)) + " mol",
    ]

    if conversion.show_steps:
        content.append("Calculation:")
        content.append(
            str(conversion.mass_grams)
            + " / "
            + str(conversion.molar_mass)
            + " = "
            + str(round(conversion.moles, 4))
        )

    content.append(Button("Back to History", "history"))
    content.append(Button("Back to Home", "index"))

    return Page(state, content)


# ROUTE 5: CONVERSION HISTORY

@route
def history(state: State) -> Page:

    content = [
        Header("Conversion History"),
        "Here are your saved conversions:",
    ]

    if not state.conversions:
        content.append("You have not made any conversions yet.")

    else:
        for index, conversion in enumerate(state.conversions):
            content.append(
                Text(
                    conversion.element_name
                    + ": "
                    + str(round(conversion.moles, 4))
                    + " mol"
                )
            )
            content.append(
                Button(
                    "View Details",
                    "conversion_details",
                    [Argument("index", index)],
                )
            )

    content.append(Button("Clear History", "clear_history"))
    content.append(Button("Make a New Conversion", "conversion_form"))
    content.append(Button("Back to Home", "index"))

    return Page(state, content)


# ROUTE 6: CLEAR HISTORY

@route
def clear_history(state: State) -> Page:
    state.conversions = []
    state.last_element = ""

    return Page(
        state,
        [
            Header("History Cleared"),
            "Your saved conversions have been cleared.",
            Button("View History", "history"),
            Button("Back to Home", "index"),
        ],
    )


# ROUTE 7: ABOUT PAGE

@route
def about(state: State) -> Page:
    return Page(
        state,
        [
            Header("About MoleMate"),
            "MoleMate helps students convert mass measurements into moles.",
            "It uses the formula:",
            bold("Moles = Mass / Molar Mass"),
            "Enter the mass in grams and the molar mass in grams per mole.",
            Button("Start a Conversion", "conversion_form"),
            Button("Back to Home", "index"),
        ],
    )


# ROUTE 8: TOGGLE CALCULATION STEPS

@route
def toggle_steps(state: State) -> Page:
    state.show_steps = not state.show_steps

    if state.show_steps:
        message = "Calculation steps are now turned on."
    else:
        message = "Calculation steps are now turned off."

    return Page(
        state,
        [
            Header("Calculation Preferences"),
            message,
            Button("Back to Home", "index"),
        ],
    )


# START THE WEBSITE

start_server(State([], 0, "", True))
