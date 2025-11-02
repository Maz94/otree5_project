from otree.api import Bot
from . import C, Decision, Results  # ✅ You don't need to import WaitPage

class PlayerBot(Bot):
    def play_round(self):
        # ✅ Get participant profile safely
        profile = self.participant.vars.get('profile', {})
        env_values = int(profile.get('environmental_values', 4))
        social_values = int(profile.get('social_values', 4))

        # ✅ Decide generous or selfish strategy
        generous = (env_values + social_values) / 2 > 4

        data = {}
        for i in range(1, len(C.matrices) + 1):
            mat = C.matrices[i - 1]
            if not mat:
                continue

            if generous:
                best = max(mat, key=lambda x: x[1])  # maximize other
            else:
                best = max(mat, key=lambda x: x[0])  # maximize self

            data[f'svo_choice_{i}_self'] = best[0]
            data[f'svo_choice_{i}_other'] = best[1]

        # ✅ Only yield the Decision page
        yield Decision, data

        # ✅ WaitPage is handled automatically

        # ✅ Then yield the Results page
        yield Results
