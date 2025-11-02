from otree.api import *


class C(BaseConstants):
    NAME_IN_URL = 'load_endowment'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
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


page_sequence = [

]
