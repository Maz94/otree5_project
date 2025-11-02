from otree.api import *
import os, random, json, copy, psycopg2
from sqlalchemy import create_engine
from decimal import Decimal


def length(value):
    return len(value)


def get_loss_count(session):
    return session.vars.get("loss_count", 0)


def increment_loss_count(session):
    session.vars["loss_count"] = get_loss_count(session) + 1


# ***********************ee********************************************************************************************* #
# *** CLASS CONSTANTS *** #
# ******************************************************************************************************************** #


# -----------------------------
# Helper function
# -----------------------------
def get_endowment_from_db(player, alias=None, phone_number=None):
    """
    Retrieve endowment stored in participant.vars from any app in the same session.
    """
    for participant in player.session.get_participants():
        if alias and participant.vars.get('alias_code') == alias:
            print(f"✅ Found by alias: {alias} → {participant.vars.get('endowment')}", flush=True)
            return participant.vars.get('endowment')
        if phone_number and participant.vars.get('phone_last_4_digits') == phone_number:
            print(f"✅ Found by phone: {phone_number} → {participant.vars.get('endowment')}", flush=True)
            return participant.vars.get('endowment')

    print(f"❌ No match found for alias={alias}, phone={phone_number}", flush=True)
    return None


class C(BaseConstants):
    NAME_IN_URL = 'MPLTEST'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1

    PREDEFINED_CODE = "EXP2025"

    # Define minimum time per page (in seconds)
    MIN_TIME_PER_PAGE = {

        "Instructions": 1,
        "Introduction": 1,
        "PracticeResults": 1,
        "Decision": 1,
        "Comprehension": 1,
        "Questionnaire": 1,
        "Results": 1

    }

    # Practice Lotteries
    practice_lotteries = [
        {'x1': 100, 'x2': 0, 'p1': 0.3, 'p2': 0.7, 'y': 50, 'externality_risky_practice': 1,
         'externality_safe_practice': 1},
        {'x1': 80, 'x2': -40, 'p1': 0.8, 'p2': 0.2, 'y': -20, 'externality_risky_practice': 1,
         'externality_safe_practice': 0},
        {'x1': -60, 'x2': 0, 'p1': 0.5, 'p2': 0.5, 'y': -30, 'externality_risky_practice': 1,
         'externality_safe_practice': 1},
        {'x1': 15, 'x2': 0, 'p1': 0.5, 'p2': 0.5, 'y': 5, 'externality_risky_practice': 1,
         'externality_safe_practice': 1},
        {'x1': 40, 'x2': -10, 'p1': 0.3, 'p2': 0.7, 'y': -20, 'externality_risky_practice': 1,
         'externality_safe_practice': 0},
        {'x1': -30, 'x2': 0, 'p1': 0.8, 'p2': 0.2, 'y': -10, 'externality_risky_practice': 0,
         'externality_safe_practice': 1},
    ]
    num_practice = 3  # Practice lotteries (lotteries 4-6)
    num_comprehension = 3  # Comprehension lotteries (lotteries 1-3)

    # --------------------------Constants.x1_gains_neutralConstants.x1_gains_neutral-------------------------------------------------------------------------------------- #
    # --- Task-specific Settings --- #
    # ---------------------------------------------------------------------------------------------------------------- #

    # lottery payoffs
    # "high" and "low" outcomes (in currency units set in settings.py) of "lottery A" and "lottery B"

    x1 = [
        0, 0, 4, 1, 1, 1, -10, -8, -3, -11, -5, -11, -9, -8, -5, -9, -9, -2, -4, -10, -3, -2, 3, -7, 3, 0, 8, 7, 3, -4,
        -6, -9, -10, -8, -10, -10, -9, 6, -8, -2, 2, -8, -7, -9, 5, -10]

    x2 = [1, 1, 5, 8, 8, 4, -7, -7, -2, -9, -1, -7, -5, -5, 11, 5, -1, 5, 11, 7, 6, 11, 8, 6, 8, 2, 10, 9, 8, -3, -5,
          -6, -5, -2, -6, -5, -6, 8, 10, 5, 10, 0, 11, 6, 10, 8]

    p1 = [0.9, 0.2, 0.6, 0.9, 0.2, 0.2, 0.1, 0.4, 0.1, 0.8, 0.3, 0.5, 0.6, 0.9, 0.6, 0.6, 0.4, 0.5, 0.2, 0.6, 0.4, 0.8,
          0.4, 0.7, 0.2, 0.7, 0.1, 0.9, 0.3, 0.6, 0.2, 0.3, 0.6, 0.2, 0.3, 0.1, 0.8, 0.7, 0.2, 0.2, 0.5, 0.3, 0.5, 0.3,
          0.9, 0.6
          ]

    y = [11, 2, 0, 11, 1, 9, -1, -6, -1, -7, -2, -8, -2, -2, 2, -2, 1, 5, -1, -4, 10, -2, -10, -9, 11, 10, 1, 10, 2, -5,
         -8,
         -4, -7, -11, -5, -1, -5, -3, 8, 3, -7,
         4, -3, -3, -6, -8
         ]

    externality_risky = [6, 6, 3, 3, 6, 3, 3, 3, 6, 0, 6, 6, 3, 6, 6, 3, 6, 6, 6, 3, 6, 0, 3, 6, 0, 0, 0, 0, 0, 0, 0, 0,
                         0, 0, 0,
                         0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
                         ]

    externality_safe = [0, 0, 6, 3, 6, 0, 0, 6, 3, 6, 0, 6, 6, 3, 3, 6, 3, 0, 6, 0, 3, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
                        0, 0, 0, 0, 0,
                        0, 0, 0, 0, 0, 0, 0, 0, 0
                        ]

    p2 = [1 - p for p in p1]  # Calculate p1 from p2 dynamically
    externality_value = 1
    # number of binary choices between "lottery A" and "lottery B"
    num_tasks = length(x1)  # Total number of rounds
    num_choices = 4
    decrement_amount = 1

    num_payoff = 5
    num_practice = 3

    # ---------------------------------------------------------------------------------------------------------------- #
    # --- Overall Settings and Appearance --- #
    # ---------------------------------------------------------------------------------------------------------------- #

    # order choices between lottery pairs randomly

    condition_to_shuffle = False  # Shuffle the decision screens
    condition_to_shuffle_safe_choices = False  # Shuffle the safe choices
    # enforce consistency, i.e. only allow for a single switching point
    # if <enforce_consistency = True>, all options "A" above a selected option "A" are automatically selected
    # similarly, all options "B" below a selected option "B" are automatically checked, implying consistent choices
    # note that <enforce_consistency> is only implemented if <one_choice_per_page = False> and <random_order = False>
    enforce_consistency = False  # Use only if condition_to_shuffle_safe_choices = False

    # depict probabilities as percentage numbers
    # if <percentage = True>, the probability of outcome "high" will be displayed as percentage number
    # if <percentage = False>, the probabilities will be displayed as fractions, i.e. "1/X", "2/X", etc.
    percentage = True

    # show progress bar
    # if <progress_bar = True> and <one_choice_per_page = True>, a progress bar is rendered
    # if <progress_bar = False>, no information with respect to the advance within the task is displayed
    # the progress bar graphically depicts the advance within the task in terms of how many decision have been made
    # further, information in terms of "page x out of <num_choices>" (with x denoting the current choice) is provided
    progress_bar = True

    # show instructions page
    # if <instructions = True>, a separate template "Instructions.html" is rendered prior to the task
    # if <instructions = False>, the task starts immediately (e.g. in case of printed instructions)
    instructions = True
    comprehension = True

    practice = True

    # show results page summarizing the task's outcome including payoff information
    # if <results = True>, a separate page containing all relevant information is displayed after finishing the task
    # if <results = False>, the template "Decision.html" will not be rendered
    results = True

    # ---------------------------------------------------------------------------------------------------------------- #
    # --- oTree Settings (Don't Modify) --- #
    # ---------------------------------------------------------------------------------------------------------------- #

    name_in_url = 'mpl'
    players_per_group = None

    num_rounds = 1


from otree.api import (
    models, widgets, BaseSubsession, BaseGroup, BasePlayer,
    Currency as c, currency_range
)
import csv

author = 'Amazigh Ferhati'

doc = """
Multiple price list task as proposed by Holt/Laury (2002), American Economic Review 92(5).
"""


# **********a**********************************************************************************************************#
# *** CLASS SUBSESSION
# ********************************************************************************************************************#
class Subsession(BaseSubsession):
    def creating_session(self):
        # ✅ Initialize loss counter once per session
        if 'loss_count' not in self.session.vars:
            self.session.vars['loss_count'] = 0

        n = int(C.num_choices)  # Number of choices per round
        m = int(C.num_tasks)  # Number of rounds

        for p in self.get_players():
            # Randomly assign treatment
            assigned_treatment = 'green' if p.id_in_group % 2 == 0 else 'brown'
            p.participant.vars['treatment'] = assigned_treatment

            print(f"Participant {p.id_in_group} assigned to {assigned_treatment} treatment")

            # Initialize overall choice tracking lists
            p.participant.vars['mpl_choices'] = []
            p.participant.vars['choices_made'] = []

            # Create and possibly shuffle round indices
            round_indices = list(range(m))
            if C.condition_to_shuffle:
                random.shuffle(round_indices)

            p.participant.vars['round_order'] = copy.deepcopy(round_indices)
            p.participant.vars['current_round_index'] = 0

            print("Round indices (shuffled):", round_indices)

            # Copy constant lists
            x1_copy = C.x1.copy()
            x2_copy = C.x2.copy()
            p1_copy = C.p1.copy()
            p2_copy = C.p2.copy()
            y_copy = C.y.copy()
            externality_risky_copy = C.externality_risky.copy()
            externality_safe_copy = C.externality_safe.copy()

            for round_index in round_indices:
                print(f"Processing Round {round_index + 1} for Participant {p.id_in_group}")

                current_x1 = c(x1_copy[round_index])
                current_x2 = c(x2_copy[round_index])
                current_p1 = p1_copy[round_index]
                current_p2 = p2_copy[round_index]
                current_y = c(y_copy[round_index])

                # ✅ Treatment-specific externalities
                if assigned_treatment == 'green':
                    current_externality_risky = c(externality_risky_copy[round_index]) * c(C.externality_value)
                    current_externality_safe = c(externality_safe_copy[round_index]) * c(C.externality_value)
                else:  # brown treatment (negative externalities)
                    current_externality_risky = c(externality_risky_copy[round_index]) * (-c(C.externality_value))
                    current_externality_safe = c(externality_safe_copy[round_index]) * (-c(C.externality_value))

                decrement_amount = C.decrement_amount
                indices_choices = list(range(1, n + 1))

                p1_list = [f"{int(current_p1 * 100)}%" if (
                            current_p1 * 100).is_integer() else f"{current_p1 * 100:.1f}%"] * n
                p2_list = [f"{int(current_p2 * 100)}%" if (
                            current_p2 * 100).is_integer() else f"{current_p2 * 100:.1f}%"] * n

                lottery_hi = [current_x1] * n
                lottery_lo = [current_x2] * n
                externality_risky = [current_externality_risky] * n
                externality_safe = [current_externality_safe] * n

                # Safe outcomes move upward or downward depending on sign
                safe_outcome_list = [
                    (current_y + (i * decrement_amount)) if current_y >= 0
                    else (current_y - (i * decrement_amount))
                    for i in range(n)
                ]

                # Generate fields & tuples
                form_fields = [f'choice_{round_index + 1}_{k}' for k in range(1, n + 1)]
                round_choices = list(
                    zip(indices_choices, form_fields, lottery_hi, p1_list, lottery_lo, p2_list, safe_outcome_list,
                        externality_risky, externality_safe))

                # Optional safe-choice shuffling
                if C.condition_to_shuffle_safe_choices:
                    random.shuffle(round_choices)

                # Store per-round and overall
                round_var_name = f'mpl_choices_round_{round_index + 1}'
                p.participant.vars[round_var_name] = round_choices
                p.participant.vars['mpl_choices'].extend(round_choices)


# ******************************************************************************************************************** #
# *** CLASS GROUP
# ******************************************************************************************************************** #
class Group(BaseGroup):
    pass


# ******************************************************************************************************************** #
# *** CLASS PLAYER
# ******************************************************************************************************************** #
class Player(BasePlayer):
    label = models.StringField()

    entry_code = models.StringField(label="Veuillez entrer le code fourni par l'expérimentateur.")

    page_pass_time = models.FloatField(blank=True)  # Allow None initially

    move_to_next = models.BooleanField(initial=False)  # Tracks if "Next" button is clicked
    alias_code = models.StringField(
        label="Entrez votre alias (4 à 6 caractères)",
        blank=True
    )
    phone_last_4_digits = models.StringField(
        label="Ou entrez les 4 derniers chiffres de votre numéro de téléphone",
        blank=True,
        max_length=4,
        min_length=4,
    )
    endowment = models.CurrencyField(initial=0)

    #
    decision_payoff = models.CurrencyField(initial=0)
    #
    final_earnings = models.CurrencyField(initial=0)
    # Total Externality Generated
    total_externality = models.CurrencyField(initial=0)

    # --- Declared First Session Earnings & Amount Brought ---
    first_session_earnings = models.CurrencyField(
        label="Combien d’argent aviez-vous gagné lors de la première partie de l’expérience ?",
        min=0
    )

    amount_brought = models.CurrencyField(
        label="Combien d’argent vous reste-t-il de la première partie de l’expérience ?",
        min=0
    )

    reason_for_difference = models.LongStringField(
        label="Si le montant que vous avez apporté est différent de celui gagné lors de la première session, veuillez expliquer pourquoi.",
        blank=True
    )

    equivalent_expense = models.StringField(
        label="Si vous deviez comparer ce montant à une dépense quotidienne, laquelle serait-ce ?",
        choices=[
            "Un repas au restaurant",
            "Un panier de courses pour quelques jours",
            "Une facture (électricité, internet, etc.)",
            "Un abonnement mensuel (Netflix, salle de sport, forfait téléphonique)"
        ],
        widget=widgets.RadioSelect
    )

    pain_of_losing = models.IntegerField(
        label="Si vous perdiez cet argent, à quel point cela vous affecterait-il ?",
        min=1, max=7
    )

    emotional_attachment = models.IntegerField(
        label="À quel point vous sentez-vous attaché(e) à \'argent gagné lors de la première session ?",
        min=1, max=7
    )

    strategy_change = models.StringField(
        label="Allez-vous modifier votre stratégie par rapport à la première session ?",
        choices=[
            "Oui, je vais être plus prudent(e)",
            "Oui, je vais prendre plus de risques",
            "Non, je vais adopter la même stratégie",
            "Je ne sais pas encore"
        ],
        widget=widgets.RadioSelect
    )

    question1 = models.StringField(
        choices=[('option1', '0 €, et une externalité est générée.'),
                 ('option2', '50 €, et une externalité est générée.')],
        label="Si le faible résultat se produit (70 % de chance) dans l'option A, que recevrez-vous ?",
        widget=widgets.RadioSelect
    )

    question2 = models.StringField(
        choices=[('option1', 'Vrai'), ('option2', 'Faux')],
        label="Vrai ou Faux : Vous êtes responsable du paiement du coût de l'externalité générée par l'option A.",
        widget=widgets.RadioSelect
    )

    question3 = models.StringField(
        choices=[('option1', '-20 €, et une externalité est générée.'),
                 ('option2', "-20 €, et aucune externalité n'est générée.")],
        label="Si vous choisissez l'Option B, quel est le résultat ?",
        widget=widgets.RadioSelect
    )
    question4 = models.StringField(
        choices=[('option1', 'Vrai'), ('option2', 'Faux')],
        label="Vrai ou Faux : Des externalités sont générées par l'option A et l'option B dans ce scénario.",
        widget=widgets.RadioSelect
    )
    question5 = models.StringField(
        choices=[('option1', '0€'), ('option2', '0€, sans externalité')],
        label="Si l'option A aboutit au résultat élevé, que recevrez-vous ?",
        widget=widgets.RadioSelect
    )
    question6 = models.StringField(
        choices=[('option1', "L'externalité est toujours générée"), ('option2', 'Aucune externalité n\'est générée')],
        label="Si l'option A aboutit à 0 €, que se passe-t-il avec l'externalité ?",
        widget=widgets.RadioSelect
    )
    question7 = models.StringField(
        choices=[('option1', 'Vrai'), ('option2', 'Faux')],
        label="Vrai ou Faux: Votre capital initial gagné lors de la session précédente sera utilisé au cours de l’expérience.",
        widget=widgets.RadioSelect
    )
    question8 = models.StringField(
        choices=[('option1', '10kg'), ('option2', '5kg'), ('option3', '20kg')],
        label="Le projet South Pole finance des initiatives environnementales en réduisant les émissions de CO₂. Selon vous, combien de kilogrammes de CO₂ peuvent être compensés par un don de 5€ ?",
        widget=widgets.RadioSelect
    )
    question9 = models.StringField(
        choices=[('option1', 'Vrai'), ('option2', 'Faux')],
        label="Vrai ou Faux: Dans cette expérience, en fonction de vos décisions et du hasard, vous pouvez aussi perdre de l’argent et terminer l’expérience avec moins d’argent que ce que vous aviez au départ.",
        widget=widgets.RadioSelect
    )
    comprehension_attempts = models.IntegerField(initial=0)

    comprehension_errors = models.IntegerField(initial=0)
    # Store choices made as a JSON string
    choices_made = models.LongStringField(
        doc="Stores the list of choices made by the player during the experiment"
    )
    # Store the randomly selected choices for payoff
    selected_choices = models.LongStringField(
        doc="Stores the randomly selected choices for payoff"
    )
    # Store detailed results for each draw (lottery outcomes and payoffs)
    detailed_results = models.LongStringField(
        doc="Detailed results showing draw, payoff, and externality"
    )

    practice_choice = models.StringField(
        choices=['Safe', 'Risky'],
        widget=widgets.RadioSelect,
        label="Which option do you choose?"
    )
    comprehension_answer = models.StringField(
        label="What was the result of the last draw?"
    )

    def has_reached_max_attempts(self):
        return self.comprehension_attempts >= 2

    # Dynamically create fields for each choice
    for task_number in range(1, C.num_tasks + 1):
        for choice_number in range(1, C.num_choices + 1):
            locals()[f'choice_{task_number}_{choice_number}'] = models.StringField(
                choices=['Safe', 'Risky'],
                doc=f"Player's decision for task {task_number}, choice {choice_number}.",
                widget=widgets.RadioSelect
            )
    del task_number, choice_number

    # Satisfaction with the final payoff
    satisfaction = models.IntegerField(
        label="Comment évaluez-vous votre satisfaction par rapport à vos gains finaux ?",
        choices=[[i, str(i)] for i in range(1, 8)],
        widget=widgets.RadioSelectHorizontal
    )

    # Perceived contribution to the environment
    env_contribution = models.IntegerField(
        label="Pensez-vous avoir contribué de manière positive à l’environnement au cours de cette expérience ?",
        choices=[[i, str(i)] for i in range(1, 8)],
        widget=widgets.RadioSelectHorizontal
    )

    # Influence of externalities on decisions
    externalities_influence = models.IntegerField(
        label="À quel point les externalités ont-elles influencé vos choix ?",
        choices=[[i, str(i)] for i in range(1, 8)],
        widget=widgets.RadioSelectHorizontal
    )

    factors_influencing_choices = models.StringField(
        label="Quels éléments ont le plus influencé vos décisions aujourd\'hui ?",
        choices=[
            "Maximiser mes gains",
            "Éviter de perdre de l\'argent",
            "L\'impact environnemental",
            "L\'impact social",
            "Je privilégie la sécurité à l\'incertitude",
            "Autre"
        ],
        widget=widgets.RadioSelect
    )

    # Open-ended response: Any additional comments
    comments = models.LongStringField(
        label="Avez-vous des commentaires sur l’expérience ou le système de rémunération ?",
        blank=True
    )

    # Additional fields for the player's decisions and results
    task_index = models.IntegerField(initial=0)
    random_draw = models.IntegerField(
        doc="Random draw to determine whether to pay the 'high' or 'low' outcome of the randomly picked lottery."
    )
    choice_to_pay = models.StringField(
        doc="Choice to pay for the participant, determined at random."
    )

    inconsistent = models.IntegerField(
        initial=0,
        doc="Indicator for inconsistent choices (1 if inconsistent, 0 if consistent)."
    )
    switching_row = models.IntegerField(
        doc="The switching row where the participant switches from Safe to Risky."
    )

    # Determine consistency of choices
    #
    #
    #    def set_consistency(self):
    #    n = Constants.num_choices * Constants.num_tasks  # Total number of choices

    # Replace 'Safe' with 1 and 'Risky' with 0 for consistency check
    #   self.participant.vars['mpl_choices_made'] = [
    ##       1 if j == 'Safe' else 0 for j in self.participant.vars['mpl_choices']
    #   ]

    # Check for multiple switching behavior (inconsistency)
    #  for j in range(1, n):
    #    choices = self.participant.vars['mpl_choices_made']
    #    self.inconsistent = 1 if choices[j] > choices[j - 1] else 0
    #     if self.inconsistent == 1:
    #          break

    # Determine the switching row
    def set_switching_row(self):
        # Set switching point to the row number of the first 'Risky' choice
        if self.inconsistent == 0:
            self.switching_row = sum(self.participant.vars['mpl_choices_made']) + 1


# ******************************************************************************************************************** #
# *** PAGE DECISION *** #
# ******************************************************************************************************************** #
class CurrencyEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Currency):
            return float(obj)
        return super().default(obj)


# -----------------------------
# Pages
# -----------------------------
class RetrieveEndowment(Page):
    form_model = 'player'
    form_fields = ['alias_code', 'phone_last_4_digits']

    def before_next_page(player, timeout_happened):
        alias = player.alias_code.strip() if player.alias_code else None
        phone = player.phone_last_4_digits.strip() if player.phone_last_4_digits else None

        # ✅ pass 'player' instead of 'subsession'
        endowment = get_endowment_from_db(player, alias=alias, phone_number=phone)

        player.endowment = endowment if endowment is not None else 0
        player.participant.vars['endowment'] = player.endowment

        print(f"✅ Player {player.participant.id_in_session} → Endowment: {player.endowment}", flush=True)


class WaitForExperimenter(Page):
    """Participants see their endowment and must enter the code given by the experimenter."""

    form_model = 'player'
    form_fields = ['entry_code']

    def vars_for_template(player):
        total = player.participant.vars.get("endowment", 0)
        alias = player.participant.vars.get("alias_code", "—")
        phone = player.participant.vars.get("phone_last_4_digits", "—")

        return dict(
            endowment=f"{total:.2f}",
            alias_code=alias,
            phone_last_4_digits=phone
        )

    def error_message(player, values):
        correct_code = "EXP2025"  # ✅ your predefined experiment code
        if values['entry_code'] != correct_code:
            return "Code incorrect. Veuillez réessayer."
        else:
            player.participant.vars['verified'] = True
            print(f"✅ Participant {player.participant.id_in_session} verified with code {values['entry_code']}")


class Introduction(Page):
    def vars_for_template(self):
        return {
            "min_time_seconds": C.MIN_TIME_PER_PAGE["Introduction"],

        }


class Questionnaire(Page):
    form_model = 'player'
    form_fields = [
        'first_session_earnings', 'amount_brought', 'reason_for_difference',
        'equivalent_expense',
        'pain_of_losing', 'emotional_attachment'
    ]

    def vars_for_template(self):
        return {
            "min_time_seconds": C.MIN_TIME_PER_PAGE["Questionnaire"],
            "use_sliders": True,
            "slider_questions": [
                ("pain_of_losing", "Si vous perdiez cet argent, à quel point cela vous affecterait-il ?"),
                ("emotional_attachment",
                 "À quel point vous sentez-vous émotionnellement attaché(e) à l'argent gagné lors de la première session ?")
            ]
        }

    def error_message(self, values):
        # Ensure an explanation is provided and contains at least 30 characters
        if float(values["first_session_earnings"]) != float(values["amount_brought"]):
            if not values["reason_for_difference"] or len(values["reason_for_difference"].strip()) < 30:
                return "Veuillez fournir une explication d'au moins 30 caractères si le montant apporté est différent de celui gagné."


class Instructions(Page):

    def is_displayed(self):
        # Only display instructions in round 1
        return self.subsession.round_number == 1

    def vars_for_template(self):
        return {
            'num_choices': len(self.participant.vars.get('mpl_choices', [])),
            'treatment': self.participant.vars.get('treatment', 'neutral'),
            'num_payoff': C.num_payoff,
            'endowment': c(self.participant.vars.get('endowment', 0)),
            "min_time_seconds": C.MIN_TIME_PER_PAGE["Instructions"]

        }


class Comprehension(Page):
    form_model = 'player'
    form_fields = ['question1', 'question2', 'question3', 'question4', 'question5', 'question6', 'question7',
                   'question8', 'question9']
    # Define explanations for incorrect answers
    explanations = {
        'question1': "Dans l'Option A, si l'issue défavorable se produit, vous recevez 0 €, mais l'externalité s'applique toujours.",
        'question2': "L'externalité est prise en charge par l'expérimentateur, pas par vous. Les externalités n'affectent pas votre gain final.",
        'question3': "Dans ce scénario, l'option sûre entraîne une perte de -20 €, mais ne génère pas d'externalité.",
        'question4': "Dans ce scénario, seule l'Option A génère une externalité.",
        'question5': "Dans ce scénario, l'issue élevée de l'Option A est de 0 €. ",
        'question6': "Même si vous recevez 0 € en choisissant l'Option A, l'externalité est produite indépendamment du résultat monétaire.",
        'question7': "Vrai, l'argent gagné lors de la session précédente sera utilisée lors de cette seconde session.",
        'question8': "Une donation de 5€ équivaut à une compensation de 5kg de CO2.",
        'question9': "Votre capital initial peut être affecté par vos décisions, et dans certaines situations, vous pourriez terminer l’expérience avec moins d’argent que ce que vous aviez au départ."
    }

    def get_form_fields(self):
        # If you need dynamic form fields, calculate them here
        return self.form_fields

    def vars_for_template(self):
        # Extract the first 3 lotteries for comprehension
        comprehension_lotteries = C.practice_lotteries[:3]
        # Apply externality multiplier based on treatment
        treatment_multiplier = 3 if self.participant.vars.get('treatment') == 'green' else -3
        # Extract relevant data as lists and format for display
        lottery_hi = [f"{float(lottery['x1']):.0f}" for lottery in comprehension_lotteries]  # Format as integer string
        lottery_lo = [f"{float(lottery['x2']):.0f}" for lottery in comprehension_lotteries]
        p1 = [int(lottery['p1'] * 100) for lottery in comprehension_lotteries]  # Convert to percentage
        p2 = [int(lottery['p2'] * 100) for lottery in comprehension_lotteries]
        safe_outcome = [float(lottery['y']) for lottery in comprehension_lotteries]
        ext_risky = [int(lottery['externality_risky_practice'] * treatment_multiplier) for lottery in
                     comprehension_lotteries]
        ext_safe = [int(lottery['externality_safe_practice'] * treatment_multiplier) for lottery in
                    comprehension_lotteries]

        return {
            'task_number': self.player.task_index + 1,
            'lottery_hi': lottery_hi,
            'lottery_lo': lottery_lo,
            'p1': p1,
            'p2': p2,
            'safe_outcome': safe_outcome,
            'ext_risky': ext_risky,
            'ext_safe': ext_safe,
            'formfields': self.form_fields,  # Use form_fields directly
            "min_time_seconds": C.MIN_TIME_PER_PAGE["Comprehension"],
            'treatment': self.participant.vars.get('treatment', 'neutral'),

        }

    def error_message(self, values):
        correct_answers = {
            'question1': 'option1',
            'question2': 'option2',
            'question3': 'option2',
            'question4': 'option2',
            'question5': 'option1',
            'question6': 'option1',
            'question7': 'option1',
            'question8': 'option2',
            'question9': 'option1'
        }

        errors = []

        for field, correct in correct_answers.items():
            if values[field] != correct:
                explanation = self.explanations.get(field, "Vérifiez vos réponses s'il vous plaît.")
                errors.append(
                    f"<p>- La réponse à la {field.replace('question', 'question ')} est incorrecte: {explanation}</p>")

        # Allow progress if no errors
        if not errors:
            self.participant.vars['comprehension_attempts'] = 0
            return None
        else:
            # Increment attempt counter
            self.participant.vars['comprehension_attempts'] = self.participant.vars.get('comprehension_attempts', 0) + 1
            # Store errors in participant vars to persist for the next render
            self.participant.vars['comprehension_errors'] = errors
            # Return errors as separate sentences on new lines
            return "\n".join(errors)  # Join errors with newline characters


class Practice(Page):
    form_model = 'player'

    def get_form_fields(self):
        return ['practice_choice']

    def vars_for_template(self):
        # Translate practice task index (1, 2, 3) to lottery index (4, 5, 6)
        practice_index = self.task_index
        lottery = C.practice_lotteries[practice_index + 3]  # Start from lottery 4

        # Apply externality multiplier based on treatment
        treatment_multiplier = 3 if self.participant.vars.get('treatment') == 'green' else -3
        ext_risky = lottery['externality_risky_practice'] * treatment_multiplier
        ext_safe = lottery['externality_safe_practice'] * treatment_multiplier

        return {
            'task_number': practice_index + 1,  # Show practice task 1, 2, 3
            'lottery_hi': lottery['x1'],
            'lottery_lo': lottery['x2'],
            'p1': lottery['p1'] * 100,
            'p2': lottery['p2'] * 100,
            'safe_outcome': lottery['y'],
            'ext_risky': ext_risky,
            'ext_safe': ext_safe,
            'treatment': self.participant.vars.get('treatment', 'neutral'),

        }

    def before_next_page(self, timeout_happened=False):
        draw = (random.uniform(0, 1))
        practice_index = self.task_index
        lottery = C.practice_lotteries[practice_index + 3]  # Correct lottery index

        # Apply externality multiplier
        treatment_multiplier = 3 if self.participant.vars.get('treatment') == 'green' else -3
        ext_risky = lottery['externality_risky_practice'] * treatment_multiplier
        ext_safe = lottery['externality_safe_practice'] * treatment_multiplier

        # Calculate result based on the draw
        if self.practice_choice == 'Risky':
            result = lottery['x1'] if draw <= lottery['p1'] else lottery['x2']
            externality_value = ext_risky
        else:
            result = lottery['y']
            externality_value = ext_safe
        # Format the draw as a whole number
        draw_percentage = round(draw * 100)
        # Store practice choices with externalities
        if 'practice_choices' not in self.participant.vars:
            self.participant.vars['practice_choices'] = []

        self.participant.vars['practice_choices'].append({
            'task_number': practice_index + 1,  # Practice task 1, 2, 3
            'choice_made': self.practice_choice,
            'lottery_hi': lottery['x1'],
            'lottery_lo': lottery['x2'],
            'p1': lottery['p1'] * 100,
            'p2': lottery['p2'] * 100,
            'safe_outcome': lottery['y'],
            'result': result,
            'draw': draw_percentage,  # Use the formatted draw value
            'ext_risky': ext_risky,
            'ext_safe': ext_safe
        })
        # Progress through practice tasks
        if practice_index < 2:  # Tasks 1, 2, 3 (indexed as 0, 1, 2)
            self.task_index += 1
        else:
            self.task_index = 0  # Reset for the next phase


class PracticeResults(Page):
    min_time_seconds = []

    def vars_for_template(self):

        # Get all practice choices from participant vars
        practice_choices = self.participant.vars.get('practice_choices', [])
        endowment = c(self.participant.vars.get('endowment',
                                                11))  # self.participant.vars['endowment']  # Endowment from previous session
        showup = 5
        # Filter only the tasks where a choice was made (ignores skipped ones)
        selected_choices = [choice for choice in practice_choices if choice['choice_made']]
        practice_total_payoff = showup + endowment
        # Randomly select one choice from the made selections
        if selected_choices:
            selected_practice = random.choice(selected_choices)
        else:
            selected_practice = None
        return {
            'practice_choices': practice_choices,
            'selected_practice': selected_practice,
            'num_tasks': C.num_tasks,
            'num_payoff': C.num_payoff,
            "min_time_seconds": C.MIN_TIME_PER_PAGE["PracticeResults"],
            "endowment": endowment,
            "showup": showup,
            "practice_total_payoff": practice_total_payoff,

        }


class Decision(Page):
    form_model = 'player'
    min_time_seconds = []

    def get_form_fields(self):
        n = int(C.num_choices)  # Number of choices per round

        # --- Retrieve the current randomized round index ---
        current_index = self.task_index

        # --- Retrieve or rebuild shuffled order if missing ---
        shuffled_rounds = self.participant.vars.get('round_order')
        if not shuffled_rounds:
            shuffled_rounds = list(range(C.num_tasks))
            random.shuffle(shuffled_rounds)
            self.participant.vars['round_order'] = shuffled_rounds

        # --- Get the specific round for this page ---
        task_index = shuffled_rounds[current_index] + 1  # 1-based index for form fields

        # --- Return the appropriate form fields ---
        form_fields = [f'choice_{task_index}_{j}' for j in range(1, n + 1)]
        return form_fields

    def vars_for_template(self):
        if not self.participant.vars.get('mpl_choices_round_1'):
            print("⚠️ No round data found — rebuilding choices dynamically.")
            self.subsession.creating_session()
        # --- Round handling ---
        current_index = self.task_index

        # Retrieve or rebuild shuffled rounds (avoid KeyError)
        shuffled_rounds = self.participant.vars.get('round_order')
        if not shuffled_rounds:
            shuffled_rounds = list(range(C.num_tasks))
            self.participant.vars['round_order'] = shuffled_rounds

        task_index = shuffled_rounds[current_index]
        total_tasks = C.num_tasks
        progress_percentage = round(max(2, ((current_index + 1) / total_tasks) * 100))

        # --- Retrieve the corresponding task's stored choices ---
        task_var_name = f'mpl_choices_round_{task_index + 1}'
        choices = copy.deepcopy(self.participant.vars.get(task_var_name))

        # ✅ Fallback if no choices found (helps debugging)
        if not choices:
            print(f"⚠️ No choices found for {task_var_name} (task_index={task_index})")
            print(f"Available keys: {[k for k in self.participant.vars.keys() if 'mpl_choices_round' in k]}")
            choices = []  # Ensure it doesn't crash

        # --- Retrieve treatment ---
        treatment = self.participant.vars.get('treatment', 'neutral')

        # --- Safely extract lists ---
        lottery_hi = [float(choice[2]) for choice in choices] if choices else [0]
        lottery_lo = [float(choice[4]) for choice in choices] if choices else [0]
        p1 = [float(choice[3].strip('%')) for choice in choices] if choices else [0]
        p2 = [float(choice[5].strip('%')) for choice in choices] if choices else [0]
        safe_outcome = [float(choice[6]) for choice in choices] if choices else [0]
        externality_risky = [float(choice[7]) for choice in choices] if choices else [0]
        externality_safe = [float(choice[8]) for choice in choices] if choices else [0]

        # --- Single-value aliases for template ---
        lottery_hi_value = lottery_hi[0]
        lottery_lo_value = lottery_lo[0]
        p1_value = p1[0]
        p2_value = p2[0]
        safe_outcome_value = safe_outcome[0]
        ext_risky_value = int(externality_risky[0])
        ext_safe_value = int(externality_safe[0])
        return {
            'choices': choices,
            'task_number': current_index + 1,
            'round_number': current_index + 1,
            'lottery_hi': lottery_hi,
            'lottery_lo': lottery_lo,
            'p1': p1,
            'p2': p2,
            'safe_outcome': safe_outcome,
            'externality_safe': externality_safe,
            'externality_risky': externality_risky,

            # --- Single-value aliases ---
            'lottery_hi_value': lottery_hi_value,
            'lottery_lo_value': lottery_lo_value,
            'p1_value': p1_value,
            'p2_value': p2_value,
            'safe_outcome_value': safe_outcome_value,
            'ext_risky_value': ext_risky_value,
            'ext_safe_value': ext_safe_value,
            'num_tasks': C.num_tasks,
            'num_choices': C.num_choices,
            'treatment': treatment,
            'total_tasks': total_tasks,
            'progress_percentage': progress_percentage,
            "min_time_seconds": C.MIN_TIME_PER_PAGE["Decision"],
        }

    def before_next_page(self, timeout_happened=False):
        task_index = self.task_index
        shuffled_rounds = copy.deepcopy(self.participant.vars['round_order'])
        round_index = shuffled_rounds[task_index]  # Get the current round index

        # Retrieve the choices for the current round
        task_var_name = f'mpl_choices_round_{round_index + 1}'
        choices = copy.deepcopy(self.participant.vars.get(task_var_name, []))

        # Initialize choices_made list if not already present
        if 'choices_made' not in self.participant.vars:
            self.participant.vars['choices_made'] = []

        # Initialize all_choices_ for participant if not present
        if 'all_choices_' not in self.participant.vars:
            self.participant.vars['all_choices_'] = []
            # Process externalities and choices
        externality_risky = [float(choice[7]) if len(choice) > 7 else 0 for choice in choices]
        externality_safe = [float(choice[8]) if len(choice) > 8 else 0 for choice in choices]

        # Store externalities in participant.vars
        self.participant.vars['Ext Risky'] = externality_risky
        self.participant.vars['Ext Safe'] = externality_safe
        self.participant.vars['ext_display'] = [
            f"+€{ext:.2f}" if ext > 0 else f"€{ext:.2f}" for ext in externality_risky
        ]
        for j, choice in enumerate(choices, start=1):
            choice_field_name = f'choice_{round_index + 1}_{j}'
            choice_value = getattr(self, choice_field_name)  # 'Safe' or 'Risky'

            # Create a dictionary with relevant information from the choice
            choice_record = {
                'participant_id': self.participant.id_in_session,
                'task_number': round_index + 1,
                'choice_number': j,
                'choice_made': choice_value,
                'x1': float(choice[2]),  # High outcome
                'p1': float(choice[3].strip('%')),  # Probability of high outcome
                'x2': float(choice[4]),  # Low outcome
                'p2': float(choice[5].strip('%')),  # Probability of low outcome
                'y': float(choice[6]),  # Safe outcome
                'externality_risky': externality_risky[j - 1],
                'externality_safe': externality_safe[j - 1],
                'field_name': choice_field_name
            }
            # Append to choices_made and all_choices_
            self.participant.vars['choices_made'].append(choice_record)
            self.participant.vars['all_choices_'].append(choice_record)

        # Debugging: Print collected choices at each stage
        print(f"Choices made for Round {round_index + 1}: {self.participant.vars['choices_made']}")

        # Get the endowment

        """Compute the final payoff while ensuring it falls between 25 and 35."""

        # Get the endowment
        endowment = c(self.participant.vars.get('endowment', 11))  # Endowment from previous session
        show_up_fee = 5  # Fixed show-up fee
        min_total = 5  # ✅ Minimum allowed total earnings (including all)
        max_total = 25  # ✅ Maximum allowed total earnings (including all)

        # Progress to next round or compute final payoff
        if self.task_index < C.num_tasks - 1:
            self.task_index += 1
            return  # Exit function early if tasks remain

        # Randomly select num_payoff choices from all collected choices
        all_choices_made = self.participant.vars['all_choices_']
        num_payoff = C.num_payoff

        # Ensure there are enough choices for selection
        if len(all_choices_made) >= num_payoff:
            selected_choices = random.sample(all_choices_made, num_payoff)
        else:
            # Duplicate choices if fewer than num_payoff exist
            selected_choices = all_choices_made * 2 if len(all_choices_made) == 1 else all_choices_made

        valid_selection_found = False
        attempt_count = 0  # Track reshuffle attempts

        while not valid_selection_found:
            selected_choices = random.sample(all_choices_made, num_payoff)

            # Store selected choices
            self.selected_choices = json.dumps(selected_choices)

            total_decision_payoff = 0  # ✅ Store total decision payoff
            total_externality = 0
            results = []

            # Compute payoff by simulating draws
            for selected in selected_choices:
                draw_result = random.uniform(0, 100)  # Simulate random draw
                if selected['choice_made'] == 'Risky':
                    decision_payoff = selected['x1'] if draw_result <= selected['p1'] else selected['x2']
                    externality = selected['externality_risky']
                else:
                    decision_payoff = selected['y']
                    externality = selected['externality_safe']

                total_decision_payoff += decision_payoff  # ✅ Accumulate payoff
                total_externality += externality

                results.append({
                    'task': selected['task_number'],
                    'choice_num': selected['choice_number'],
                    'choice_made': selected['choice_made'],
                    'field_name': selected['field_name'],
                    'draw_result': draw_result,
                    'payoff': decision_payoff,  # ✅ Store individual decision payoff
                    'externality': externality
                })

            # Compute final earnings
            final_payoff = endowment + total_decision_payoff
            # === Control target loss ratio and minimum total ===
            target_loss_ratio = 0.40  # 40% of participants should lose money
            min_final_total = 4  # No one below 4€

            N = len(self.session.get_participants())
            current_losses = get_loss_count(self.session)
            max_losses_allowed = int(target_loss_ratio * N)

            is_loss = final_payoff < endowment  # losing money this session

            # --- Step A: enforce minimum 4€ total ---
            if final_payoff < min_final_total:
                print(f"⚠️ Below minimum 4€ (got {final_payoff}). Redrawing…")
                valid_selection_found = False  # triggers redraw
            else:
                # --- Step B: check 40% loss constraint ---
                if is_loss:
                    if current_losses < max_losses_allowed:
                        # Accept this loss, increment global counter
                        increment_loss_count(self.session)
                        valid_selection_found = True
                        print(f"✅ Accepted as loss ({current_losses + 1}/{max_losses_allowed})")
                    else:
                        # Quota full → redraw a non-loss
                        print(
                            f"🔁 Loss quota reached ({current_losses}/{max_losses_allowed}). Redrawing positive outcome…")
                        valid_selection_found = False
                else:
                    # gain or equal — always accepted
                    valid_selection_found = True

        # Store final values
        self.participant.vars['selected_for_payoff'] = results
        self.participant.vars['final_payoff'] = total_decision_payoff  # ✅ Renamed from `decision_total_payoff`
        self.participant.vars['total_externality'] = total_externality

        # ✅ Save values in Player model
        self.payoff = total_decision_payoff  # ✅ Make player.payoff equal to decision payoff
        self.total_externality = total_externality
        self.final_earnings = final_payoff  # ✅ Includes show-up fee + endowment


class Results(Page):
    def vars_for_template(self):
        selected_choices = self.participant.vars.get('selected_for_payoff', [])
        all_choices = self.participant.vars.get('all_choices_', [])

        # ✅ Get stored final payoff instead of recomputing it
        final_payoff = self.participant.vars['final_payoff']
        total_externality = self.participant.vars['total_externality']
        endowment = c(self.participant.vars.get('endowment',
                                                11))  # self.participant.vars['endowment']  # Endowment from previous session

        # ✅ Ensure draw_result is formatted as a whole number
        for result in selected_choices:
            result['draw_result'] = f"{float(result['draw_result']):.0f}" if isinstance(result['draw_result'],
                                                                                        str) else f"{result['draw_result']:.0f}"

        # ✅ Extract task and choice numbers correctly
        for choice in selected_choices + all_choices:
            if 'field_name' in choice and choice['field_name']:
                parts = choice['field_name'].split('_')
                if len(parts) == 3:
                    choice['task_number'] = parts[1]
                    choice['choice_number'] = parts[2]
            else:
                choice['task_number'] = choice.get('task_number', 'N/A')
                choice['choice_number'] = choice.get('choice_number', 'N/A')

            # Add the field_name explicitly for display
            choice['field_name_display'] = choice['field_name']

        return {
            'selected_choices': selected_choices,
            'all_choices': all_choices,
            'decision_payoff': final_payoff,  # ✅ Using `final_payoff` correctly
            'total_externality': total_externality,
            'externality_risky': self.participant.vars.get('Ext Risky', 0),
            'externality_safe': self.participant.vars.get('Ext Safe', 0),
            'externality': self.participant.vars.get('ext_display', 0),
            "min_time_seconds": C.MIN_TIME_PER_PAGE["Results"],
            'endowment': endowment,
        }

    def before_next_page(self, timeout_happened=False):
        endowment = c(self.participant.vars.get('endowment',
                                                11))  # self.participant.vars['endowment']  # Endowment from previous session

        self.participant.payoff = self.payoff + endowment
        self.payoff = self.payoff + endowment


class PayoffSummary(Page):
    def vars_for_template(self):
        # Retrieve stored values
        experiment_payoff = self.participant.vars['final_payoff']  # ✅ This is the correct decision-based payoff
        endowment = c(self.participant.vars.get('endowment',
                                                11))  # self.participant.vars['endowment']  # Endowment from previous session
        participation_fee_session_2 = 5  # Fixed participation fee for session 2
        total_externality = self.participant.vars.get('total_externality', 0)  # Total externality generated

        # ✅ Compute total final earnings while ensuring it remains within [25, 35]
        total_payoff = experiment_payoff + endowment + participation_fee_session_2

        # ✅ Store total payoff in participant vars
        self.participant.vars['total_payoff'] = total_payoff

        # ✅ Set player.payoff to only the decision payoff (not including endowment)
        self.payoff = experiment_payoff  # ✅ Ensuring consistency
        self.decision_payoff = self.payoff
        return {
            'experiment_payoff': experiment_payoff,  # ✅ This is the payoff from decisions
            'endowment': endowment,  # ✅ Endowment from session 1
            'participation_fee_session_2': participation_fee_session_2,
            'total_externality': total_externality,
            'total_payoff': total_payoff,  # ✅ Corrected total payoff
        }


class PayoffSurvey(Page):
    form_model = 'player'

    form_fields = [
        'satisfaction', 'env_contribution',
        'externalities_influence',
        'comments',
        'factors_influencing_choices'
    ]

    def vars_for_template(self):
        return {
            'formfields': self.form_fields,  # Use form_fields directly
        }


class ThankYou(Page):
    def is_displayed(self):
        return True  # Toujours afficher cette page à la fin


m = int(C.num_tasks)  # Number of rounds

page_sequence = []
page_sequence = [

    RetrieveEndowment,

    WaitForExperimenter,  # Participants wait until they enter the correct code
    Introduction,
    Questionnaire,

]

# Insert instructions at the beginning if enabled
# if Constants.instructions:
# page_sequence.insert(6, Instructions)
# if Constants.comprehension:
# page_sequence.append(Comprehension)
# Insert practice rounds if enabled
# if C.practice:
# for i in range(C.num_practice):
#  page_sequence.append(Practice)
# page_sequence.append(PracticeResults)  # Show results after practice

page_sequence += [Decision] * m  # Repeat the Decision page for each task
# Add Results page at the end if enabled
if C.results:
    page_sequence.append(Results)
page_sequence += [PayoffSummary]
# page_sequence += [PayoffSurvey]
# page_sequence += [ThankYou]
