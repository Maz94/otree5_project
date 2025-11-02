from otree.api import Bot
from . import pages
import random

class PlayerBot(Bot):
    def play_round(self):
        profile = self.participant.vars.get('profile', {})
        knowledge = profile.get('knowledge_level', 'intermediate')

        try:
            solution = self.player.compute_correct_answer()
        except Exception:
            solution = random.randint(20, 200)

        if knowledge == 'basic':
            if random.random() < 0.8:
                guess = solution + random.randint(10, 30)
            else:
                guess = solution
        elif knowledge == 'advanced':
            guess = solution + random.choice([-1, 0, 1])
        else:  # intermediate
            if random.random() < 0.7:
                guess = solution + random.randint(-5, 5)
            else:
                guess = solution

        if self.round_number == 1:
            yield pages.Instructions

        yield pages.Sum, dict(answer=guess)
