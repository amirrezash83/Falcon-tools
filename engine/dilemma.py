from enum import Enum
from dataclasses import dataclass, field
from typing import List, Tuple, Dict, Callable
import random


class Action(str, Enum):
    COOPERATE = "C" 
    DEFECT = "D"  


@dataclass
class RoundOutcome:
    round_number: int
    user_action: Action
    bot_action: Action
    user_payout: int
    bot_payout: int


class OpponentStrategy:

    @staticmethod
    def tit_for_tat(history: List[RoundOutcome]) -> Action:
        if not history:
            return Action.COOPERATE
        return history[-1].user_action

    @staticmethod
    def grudger(history: List[RoundOutcome]) -> Action:
        for r in history:
            if r.user_action == Action.DEFECT:
                return Action.DEFECT
        return Action.COOPERATE

    @staticmethod
    def pavlov(history: List[RoundOutcome]) -> Action:
        if not history:
            return Action.COOPERATE
        last = history[-1]
        if last.bot_payout >= 3:
            return last.bot_action
        return Action.DEFECT if last.bot_action == Action.COOPERATE else Action.COOPERATE

    @staticmethod
    def random_choice(history: List[RoundOutcome]) -> Action:
        return random.choice([Action.COOPERATE, Action.DEFECT])


class DilemmaEngine:
    PAYOFF_MATRIX: Dict[Tuple[Action, Action], Tuple[int, int]] = {
        (Action.COOPERATE, Action.COOPERATE): (3, 3),
        (Action.COOPERATE, Action.DEFECT): (0, 5),
        (Action.DEFECT, Action.COOPERATE): (5, 0),
        (Action.DEFECT, Action.DEFECT): (1, 1),
    }

    def __init__(
        self,
        strategy: Callable[[List[RoundOutcome]], Action] = OpponentStrategy.tit_for_tat,
        total_rounds: int = 5
    ):
        self.strategy = strategy
        self.total_rounds = total_rounds
        self.history: List[RoundOutcome] = []
        self.user_total_score = 0
        self.bot_total_score = 0

    @property
    def current_round(self) -> int:
        return len(self.history) + 1

    @property
    def is_finished(self) -> bool:
        return len(self.history) >= self.total_rounds

    def play_turn(self, user_action: Action) -> RoundOutcome:
        if self.is_finished:
            raise ValueError("بازی قبلاً به پایان رسیده است.")

        bot_action = self.strategy(self.history)
        user_payout, bot_payout = self.PAYOFF_MATRIX[(user_action, bot_action)]

        self.user_total_score += user_payout
        self.bot_total_score += bot_payout

        outcome = RoundOutcome(
            round_number=self.current_round,
            user_action=user_action,
            bot_action=bot_action,
            user_payout=user_payout,
            bot_payout=bot_payout
        )
        self.history.append(outcome)
        return outcome

    def get_summary(self) -> dict:
        return {
            "total_rounds_played": len(self.history),
            "user_score": self.user_total_score,
            "bot_score": self.bot_total_score,
            "user_cooperation_rate": round(
                sum(1 for r in self.history if r.user_action == Action.COOPERATE) / len(self.history), 2
            ) if self.history else 0.0,
            "winner": "User" if self.user_total_score > self.bot_total_score else (
                "Bot" if self.bot_total_score > self.user_total_score else "Draw"
            )
        }
