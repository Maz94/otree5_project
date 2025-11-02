from otree.api import Bot
import random
from .pages import Instructions, Results  # ✅ Import actual page classes

class PlayerBot(Bot):
    def play_round(self):
        profile = self.participant.vars.get('profile', {})
        knowledge = profile.get('knowledge_level', 'basic')

        # ✅ Step 1: Instructions
        if self.round_number == 1:
            yield Instructions

        # ✅ Step 2: Bots skip WaitToStart (it's a WaitPage)

        # ✅ Step 3: Submit words via live_method
        inserted_words = self.participant.vars.get('inserted_words', [])
        if knowledge == 'advanced':
            n = random.randint(5, 8)
        elif knowledge == 'intermediate':
            n = random.randint(3, 5)
        else:
            n = random.randint(1, 3)

        for word in random.sample(inserted_words, min(n, len(inserted_words))):
            self.call_live_method({'word': word})

        # ✅ Step 4: Finish with Results page
        yield Results
