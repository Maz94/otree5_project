from os import environ

SESSION_CONFIGS = [
    dict(
        name='experiment2025',
        display_name='Experiment 2025',
        num_demo_participants=30,
        app_sequence=[
            # 'Consent_form',
            # 'Demographics',
            # 'bret',
            #  'nle',
            #  'svo',
            #  'word_search_fr',
            'real_effort_matrice',
            #  'save_endowment',
            #   'MPLTEST',
        ],
    ),
    dict(
        name='second_session',
        display_name='Second Session',
        num_demo_participants=30,
        app_sequence=[
            'MPLTEST',
        ],
    ),
    dict(
        name='test',
        display_name='test',
        num_demo_participants=30,
        app_sequence=[
            'MPLTEST'
        ],
    ),
]

SESSION_CONFIG_DEFAULTS = dict(
    real_world_currency_per_point=1.00,
    participation_fee=5.00,
    doc="",
)

LANGUAGE_CODE = 'fr'
REAL_WORLD_CURRENCY_CODE = 'EUR'
USE_POINTS = False

ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = environ.get('OTREE_ADMIN_PASSWORD', 'admin')

DEMO_PAGE_INTRO_HTML = """
<h3>Expériences – Version oTree 5</h3>
<p>Sessions importées depuis le projet précédent.</p>
"""

SECRET_KEY = 'change-this-secret-key'

INSTALLED_APPS = ['otree']
