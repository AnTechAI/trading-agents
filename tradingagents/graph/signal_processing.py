"""Signal processing — extract BUY/SELL/HOLD rating from LLM output."""


class SignalProcessor:
    """Extract the final trading signal from the portfolio manager's report."""

    def __init__(self, llm):
        self.llm = llm

    def process_signal(self, full_signal: str) -> str:
        """Extract the rating as one of: BUY, OVERWEIGHT, HOLD, UNDERWEIGHT, SELL.

        Args:
            full_signal: The portfolio manager's full decision text.

        Returns:
            Single rating word.
        """
        messages = [
            ("system",
             "Extract the investment rating from the following text. "
             "Output EXACTLY one word — one of: BUY, OVERWEIGHT, HOLD, UNDERWEIGHT, SELL. "
             "Output ONLY the single rating word, nothing else."),
            ("human", full_signal),
        ]

        result = self.llm.invoke(messages)
        content = result.content if isinstance(result.content, str) else str(result.content)
        return content.strip().upper()
