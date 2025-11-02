from otree.api import *
import random
from otree.api import Currency as c


class C(BaseConstants):
    NAME_IN_URL = 'real_effort_matrice'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 10  # stops early when total_payoff > 10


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
        m_left = [[random.randint(1, 99) for _ in range(5)] for _ in range(5)]
        m_right = [[random.randint(1, 99) for _ in range(5)] for _ in range(5)]

        # Compute correct answer
        left_max = max(max(row) for row in m_left)
        right_max = max(max(row) for row in m_right)
        self.solution = left_max + right_max

        # Store matrices temporarily for display
        self.participant.vars["m_left"] = m_left
        self.participant.vars["m_right"] = m_right


# ============================================================
# PAGE CLASSES
# ============================================================

class Instructions(Page):
    def is_displayed(player):
        return player.round_number == 1

    def before_next_page(player, timeout_happened):
        # Keep total payoff from previous apps
        if "total_payoff" not in player.participant.vars:
            player.participant.vars["total_payoff"] = 0
        player.participant.vars["played_this_app"] = True


class Sum(Page):
    form_model = 'player'
    form_fields = ['answer']

    def is_displayed(player):
        # Only display if total < 10 and not forced to stop
        total = player.participant.vars.get("total_payoff", 0)
        stop_flag = player.participant.vars.get("stop_real_effort", False)
        return not stop_flag and total < 10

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
        # Score the answer
        is_correct = int(player.answer == player.solution)
        player.answer_correct = is_correct

        # Update number of correct answers so far
        player.num_correct = sum(p.answer_correct for p in player.in_all_rounds())

        # Pay 1 per correct answer
        player.payoff = c(is_correct)

        # Track cumulative payoff manually
        previous_total = player.participant.vars.get("total_payoff", 0)
        new_total = previous_total + is_correct
        player.participant.vars["total_payoff"] = new_total
        player.participant.payoff = c(new_total)

        # ✅ If total ≥ 10, set stop flag
        if new_total >= 10:
            player.participant.vars["stop_real_effort"] = True


class Results(Page):
    def is_displayed(player):
        """Show only once at the end or when threshold reached"""
        played = player.participant.vars.get("played_this_app", False)
        stop_flag = player.participant.vars.get("stop_real_effort", False)
        total = player.participant.vars.get("total_payoff", 0)
        return played and (stop_flag or player.round_number == C.NUM_ROUNDS)

    def vars_for_template(player):
        total_correct = sum(p.answer_correct for p in player.in_all_rounds())
        total_in_app = sum(p.payoff for p in player.in_all_rounds())
        total_across_apps = player.participant.vars.get("total_payoff", 0)
        return dict(
            total_correct=total_correct,
            total_in_app=total_in_app,
            total_across_apps=total_across_apps,
        )

    def before_next_page(player, timeout_happened):
        """Immediately jump to next app after showing this page once"""
        # ✅ Mark that real-effort task is fully done
        player.participant.vars["stop_real_effort"] = True

        # ✅ Tell oTree to stop going through more rounds
        player.participant.vars["skip_remaining_rounds_real_effort"] = True

    @staticmethod
    def app_after_this_page(player, upcoming_apps):
        """Properly skip remaining rounds and go to next app."""
        if player.participant.vars.get("skip_remaining_rounds_real_effort", False):
            # ✅ Go directly to next app in the sequence
            return upcoming_apps[0]


page_sequence = [Instructions, Sum, Results]
