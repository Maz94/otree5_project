from otree.api import Bot
import random
from . import pages
from .models import Constants
import openai

# Set your API key here
openai.api_key = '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'  # Replace with your actual key
def ask_gpt_decision(risky, safe):
    prompt = (
        f"I am deciding between two options:\n"
        f"- Risky: {risky['x1']}€ with {risky['p1']}% chance, {risky['x2']}€ with {risky['p2']}% chance.\n"
        f"- Safe: {safe['y']}€ guaranteed.\n"
        "I am moderately risk-averse. Which should I choose? Answer only 'Safe' or 'Risky'."
    )
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",  # You can change this to your preferred model
            messages=[{"role": "user", "content": prompt}],
        )
        answer = response['choices'][0]['message']['content'].strip()
        return answer
    except Exception as e:
        print(f"Error during GPT decision: {e}")
        return 'Safe'  # fallback in case of error


class PlayerBot(Bot):
    def play_round(self):
        # Always round 1 (because only 1 round total)

        # Intro pages
        yield pages.Introduction
        yield pages.Questionnaire, dict(
            first_session_earnings=100,
            amount_brought=50,
            reason_for_difference='I spent some of the money I earned on groceries and transport.',
            equivalent_expense='Un panier de courses pour quelques jours',
            pain_of_losing=3,
            emotional_attachment=4,
            strategy_change='Oui, je vais être plus prudent(e)'
        )


        yield pages.DisplayEndowment



        if Constants.practice:
            for i in range(Constants.num_practice):
                yield pages.Practice, dict(
                    practice_choice=random.choice(['Safe', 'Risky'])
                )

        yield pages.PracticeResults

        # 🚨 Now handle m Decision pages in sequence
        n = Constants.num_choices

        for decision_page_index in range(Constants.num_tasks):  # or range(m) if that's what you use
            current_index = decision_page_index
            shuffled_rounds = self.participant.vars['round_order']
            task_index = shuffled_rounds[current_index] + 1  # 1-based index

            choices = self.participant.vars[f'mpl_choices_round_{task_index}']

            decision_data = {}
            for j in range(1, n + 1):
                choice = choices[j - 1]
                risky = {
                    'x1': float(choice[2]),
                    'p1': float(choice[3].strip('%')),
                    'x2': float(choice[4]),
                    'p2': float(choice[5].strip('%')),
                }
                safe = {
                    'y': float(choice[6]),
                }
                decision = ask_gpt_decision(risky, safe)
                print(f"GPT decision for choice {j}: {decision}")  # Optional debug log

                field_name = f'choice_{task_index}_{j}'
                decision_data[field_name] = decision

            yield pages.Decision, decision_data

        # Final pages
        if Constants.results:
            yield pages.Results

        yield pages.PayoffSummary

