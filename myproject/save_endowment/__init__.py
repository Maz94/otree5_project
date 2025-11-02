from otree.api import *
import random
import string


class C(BaseConstants):
    NAME_IN_URL = 'registration'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    alias_code = models.StringField(
        label="Votre alias (4 à 6 caractères)",
        blank=True
    )
    phone_last_4_digits = models.StringField(
        label="Les 4 derniers chiffres de votre numéro de téléphone",
        blank=True
    )
    total_payoff = models.FloatField()
    endowment = models.FloatField()


# -----------------------
# Utility function
# -----------------------

def generate_random_alias():
    """Generate a random alias consisting of 6 random letters/numbers"""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))


# -----------------------
# Page
# -----------------------

class RegistrationPage(Page):
    form_model = 'player'
    form_fields = ['alias_code', 'phone_last_4_digits']

    def error_message(player, values):
        alias = values.get('alias_code')
        phone = values.get('phone_last_4_digits')

        # Validate alias
        if not alias:
            return "Veuillez entrer un alias (entre 4 et 6 caractères) ou en générer un."
        if not (4 <= len(alias) <= 6):
            return "L'alias doit contenir entre 4 et 6 caractères."

        # Check alias duplicates
        for p in player.session.get_participants():
            if p.vars.get('alias_code') == alias and p.code != player.participant.code:
                return "Cet alias est déjà utilisé. Veuillez en choisir un autre."

        # Validate phone number
        if len(phone) != 4 or not phone.isdigit():
            return "Veuillez entrer exactement 4 chiffres pour votre numéro de téléphone."

        # Check phone duplicates
        for p in player.session.get_participants():
            if p.vars.get('phone_last_4_digits') == phone and p.code != player.participant.code:
                return "Ce numéro est déjà utilisé par un autre participant."

    def vars_for_template(player):
        return {'random_alias': generate_random_alias()}

    def before_next_page(player, timeout_happened):
        total_payoff = float(player.participant.payoff or 0)

        # Si aucun gain n’est encore enregistré → on tire un montant aléatoire entre 10 et 13
        if total_payoff == 0:
            total_payoff = random.uniform(10, 13)

        # ✅ Arrondir au 0,5 le plus proche
        total_payoff = round(total_payoff * 2) / 2

        player.endowment = total_payoff
        player.total_payoff = total_payoff

        # Sauvegarde dans les vars du participant
        player.participant.vars['alias_code'] = player.alias_code
        player.participant.vars['phone_last_4_digits'] = player.phone_last_4_digits
        player.participant.vars['endowment'] = total_payoff
        player.participant.vars['total_payoff'] = total_payoff

        print(f"✅ Participant {player.participant.id_in_session} - "
              f"Alias: {player.alias_code}, Phone: {player.phone_last_4_digits}, "
              f"Endowment: {player.endowment}", flush=True)


class Results(Page):
    def vars_for_template(player):
        total = player.participant.vars.get("endowment", 0)
        return {
            "alias_code": player.alias_code,
            "phone_last_4_digits": player.phone_last_4_digits,
            "total_payoff": f"{total:.2f}"
        }


page_sequence = [RegistrationPage, Results]
