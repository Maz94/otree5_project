from otree.api import *


class C(BaseConstants):
    NAME_IN_URL = 'Consent_form'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1
    WAIT_TIME = 40  # seconds before the button becomes active


def creating_session(subsession):
    import random
    for p in subsession.get_players():
        p.participant.vars['profile'] = {
            'risk_aversion': random.choice(['low', 'medium', 'high']),
            'knowledge_level': random.choice(['basic', 'intermediate', 'advanced']),
            'environmental_values': random.randint(1, 7),
            'social_values': random.randint(1, 7),
            'demographics': {
                'age': random.randint(18, 70),
                'gender': random.choice(['male', 'female', 'non-binary']),
                'education': random.choice(
                    ['high school', 'bachelor', 'master', 'PhD']
                ),
            },
        }
        p.participant.vars['total_payoff'] = 0


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    consent_given = models.BooleanField(
        label="Je m'engage à participer aux deux phases de cette expérience et à respecter les conditions énoncées.",
        widget=widgets.CheckboxInput,
    )
    withdrawn = models.BooleanField(initial=False)


class ConsentForm(Page):
    form_model = 'player'
    form_fields = ['consent_given']

    @staticmethod
    def vars_for_template(player):
        return dict(wait_time=C.WAIT_TIME)

    @staticmethod
    def error_message(player, values):
        if player.participant.vars.get('withdrawn', False):
            return None
        if not values.get('consent_given'):
            return "Vous devez cocher cette case pour confirmer votre engagement."

    @staticmethod
    def before_next_page(player, timeout_happened):
        if player.participant.vars.get("withdrawn", False):
            player.withdrawn = True


page_sequence = [ConsentForm]
