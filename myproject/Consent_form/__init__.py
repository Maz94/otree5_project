from otree.api import *


class C(BaseConstants):
    NAME_IN_URL = 'Consent_form'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1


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
        # initialise cumulative payoff tracker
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

    def error_message(self, values):
        if self.participant.vars.get('withdrawn', False):
            return None  # skip validation if withdrawn
        if not values.get('consent_given'):
            return "Vous devez cocher cette case pour confirmer votre engagement."

    def before_next_page(self, timeout_happened):
        if self.participant.vars.get("withdrawn", False):
            self.player.withdrawn = True


page_sequence = [ConsentForm]
