from otree.api import *
import random
from otree.api import Currency as c


class C(BaseConstants):
    NAME_IN_URL = 'real_effort_matrice'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 15  # stops early when total_in_app >= 11


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    answer = models.IntegerField(label="Votre réponse :")
    solution = models.IntegerField()
    answer_correct = models.IntegerField(initial=0)
    num_correct = models.IntegerField(initial=0)

    def initialize(self):
        """Generate a new pair of 5x5 matrices and compute correct answer"""
        m_left = [[random.randint(1, 70) for _ in range(5)] for _ in range(5)]
        m_right = [[random.randint(1, 70) for _ in range(5)] for _ in range(5)]

        left_max = max(max(row) for row in m_left)
        right_max = max(max(row) for row in m_right)
        self.solution = left_max + right_max

        self.participant.vars["m_left"] = m_left
        self.participant.vars["m_right"] = m_right


# ============================================================
# PAGE CLASSES
# ============================================================

class Instructions(Page):
    def is_displayed(player):
        return player.round_number == 1

    def before_next_page(player, timeout_happened):
        # Initialise global and local tracking
        if "total_payoff" not in player.participant.vars:
            player.participant.vars["total_payoff"] = 0

        # App-specific total
        player.participant.vars["total_in_real_effort"] = 0
        player.participant.vars["stop_real_effort"] = False
        player.participant.vars["played_this_app"] = True


class Sum(Page):
    form_model = 'player'
    form_fields = ['answer']

    def is_displayed(player):
        """Show task pages while app total < 11"""
        total_in_app = player.participant.vars.get("total_in_real_effort", 0)
        stop_flag = player.participant.vars.get("stop_real_effort", False)
        return not stop_flag and total_in_app < 11

    def vars_for_template(player):
        player.initialize()

        was_correct = None
        if player.round_number > 1:
            previous = player.in_round(player.round_number - 1)
            was_correct = previous.answer_correct == 1

        return dict(
            round_number=player.round_number,
            m_left=player.participant.vars["m_left"],
            m_right=player.participant.vars["m_right"],
            num_correct=player.num_correct,
            was_correct=was_correct,
        )

    def before_next_page(player, timeout_happened):
        """Update payoffs and determine stop condition"""
        is_correct = int(player.answer == player.solution)
        player.answer_correct = is_correct

        player.num_correct = sum(p.answer_correct for p in player.in_all_rounds())
        player.payoff = c(is_correct)

        # Update totals
        prev_total_app = player.participant.vars.get("total_in_real_effort", 0)
        new_total_app = prev_total_app + is_correct
        player.participant.vars["total_in_real_effort"] = new_total_app

        prev_total_global = player.participant.vars.get("total_payoff", 0)
        player.participant.vars["total_payoff"] = prev_total_global + is_correct
        player.participant.payoff = c(player.participant.vars["total_payoff"])

        # Stop condition
        if new_total_app >= 11:
            player.participant.vars["stop_real_effort"] = True


class Results(Page):
    def is_displayed(player):
        """Show once when threshold reached or end of rounds"""
        total_in_app = player.participant.vars.get("total_in_real_effort", 0)
        stop_flag = player.participant.vars.get("stop_real_effort", False)
        return stop_flag or player.round_number == C.NUM_ROUNDS

    def vars_for_template(player):
        total_correct = sum(p.answer_correct for p in player.in_all_rounds())
        total_in_app = player.participant.vars.get("total_in_real_effort", 0)
        total_across_apps = player.participant.vars.get("total_payoff", 0)
        return dict(
            total_correct=total_correct,
            total_in_app=total_in_app,
            total_across_apps=total_across_apps,
        )

    def before_next_page(player, timeout_happened):
        player.participant.vars["stop_real_effort"] = True
        player.participant.vars["skip_remaining_rounds_real_effort"] = True

    @staticmethod
    def app_after_this_page(player, upcoming_apps):
        if player.participant.vars.get("skip_remaining_rounds_real_effort", False):
            return upcoming_apps[0]


page_sequence = [Instructions, Sum, Results]
