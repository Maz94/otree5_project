from otree.api import *


# ============================================================
# CONSTANTS (keep your existing section)
# ============================================================

class Constants(BaseConstants):
    # Your constants can stay here
    name_in_url = 'mpl'
    players_per_group = None
    num_rounds = 1
    # ... etc. (your big constants can remain unchanged)


# ============================================================
# DEMOGRAPHICS APP (oTree 5 compatible)
# ============================================================

class C(BaseConstants):
    NAME_IN_URL = 'Demographics'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    age = models.IntegerField(label='Quel est votre âge ?', min=18, max=99)

    gender = models.StringField(
        choices=[['Homme', 'Homme'], ['Femme', 'Femme'], ['Autre', 'Autre']],
        label='Quel est votre genre ?',
        widget=widgets.RadioSelect,
    )

    education = models.IntegerField(
        choices=[
            [1, 'Étudiant(e) en première année de licence'],
            [2, 'Étudiant(e) en deuxième année de licence'],
            [3, 'Étudiant(e) en troisième année de licence'],
            [4, 'Étudiant(e) en master'],
            [5, 'Autre'],
        ],
        label='Actuellement, je suis',
        widget=widgets.RadioSelect,
    )

    study_field = models.IntegerField(
        choices=[
            [1, 'Arts, Humanités ou Langues'],
            [2, 'Économie'],
            [3, 'Sciences sociales'],
            [4, 'Ingénierie ou Sciences physiques'],
            [5, 'Informatique ou Science des données'],
            [6, 'Droit, Médecine ou Dentisterie'],
            [7, 'Autre'],
        ],
        label='Quel domaine d’étude décrit le mieux votre spécialisation ?',
        widget=widgets.RadioSelect,
    )

    # Preferences
    risk_tolerance = models.IntegerField(
        label="Je préfère un gain modéré garanti plutôt qu’une opportunité de gagner plus avec un risque de perte",
        choices=[[1, 'Non, jamais'], [2, 'Plutôt non'], [3, 'Neutre'], [4, 'Plutôt oui'], [5, 'Oui, toujours']],
        widget=widgets.RadioSelect,
    )

    patience = models.IntegerField(
        label='Je suis capable d’économiser pour atteindre un objectif financier à long terme',
        choices=[[1, 'Jamais'], [2, 'Rarement'], [3, 'Neutre'], [4, 'Souvent'], [5, 'Toujours']],
        widget=widgets.RadioSelect,
    )

    altruism = models.IntegerField(
        label='Je suis prêt(e) à aider un(e) inconnu(e) sans attendre de contrepartie',
        choices=[[1, 'Non, jamais'], [2, 'Plutôt non'], [3, 'Neutre'], [4, 'Plutôt oui'], [5, 'Oui, toujours']],
        widget=widgets.RadioSelect,
    )


class Demographics(Page):
    form_model = 'player'
    form_fields = ['age', 'gender', 'education', 'study_field', 'risk_tolerance', 'patience', 'altruism']

    def before_next_page(player: Player, timeout_happened):
        profile = player.participant.vars.get('profile', {})
        profile.update({
            'age': player.age,
            'gender': player.gender,
            'education': player.education,
            'study_field': player.study_field,
            'risk_tolerance': player.risk_tolerance,
            'patience': player.patience,
            'altruism': player.altruism,
        })
        player.participant.vars['profile'] = profile


page_sequence = [Demographics]
