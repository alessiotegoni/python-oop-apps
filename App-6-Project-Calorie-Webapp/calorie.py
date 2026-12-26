class Calorie:
    def __init__(
        self, *, weight: float, height: float, age: int, temperature: float
    ) -> None:
        self.weight = weight
        self.height = height
        self.age = age
        self.temperature = temperature

    def calculate(self) -> float:
        return 10 * self.weight + 6.5 * self.height + 5 - self.temperature * 10
