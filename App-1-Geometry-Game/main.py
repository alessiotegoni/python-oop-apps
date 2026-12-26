import turtle
from random import randint


class Point:
    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y

    def falls_in_rectangle(self, rectangle: Rectangle):
        return (
            rectangle.point_a.x < self.x < rectangle.point_b.x
            and rectangle.point_a.y < self.y < rectangle.point_b.y
        )


class GUIPoint(Point):
    def draw(self, canvas: turtle.Turtle, *, size=5, color="red") -> None:
        canvas.penup()
        canvas.goto(self.x, self.y)
        canvas.pendown()
        canvas.dot(size, color)


class Rectangle:
    def __init__(self, point_a: Point, point_b: Point) -> None:
        self.point_a = point_a
        self.point_b = point_b

    @property
    def area(self):
        return self.point_b.x - self.point_a.x * self.point_b.y - self.point_a.y


class GUIRectangle(Rectangle):
    def draw(self, canvas: turtle.Turtle) -> None:
        canvas.penup()
        canvas.goto(self.point_a.x, self.point_a.y)
        canvas.pendown()

        for i in range(4):
            canvas.forward(
                self.point_b.x - self.point_a.x
                if i % 2 == 0
                else self.point_b.y - self.point_a.y
            )
            canvas.left(90)

        # self.gui.forward(self.point_b.y)
        # self.gui.left(90)
        # self.gui.forward(self.point_b.x)
        # self.gui.left(90)
        # self.gui.forward(self.point_b.y)


def main():
    myturtle = turtle.Turtle()

    while True:
        # Create rectangle object
        gui_rectangle = GUIRectangle(
            Point(randint(100, 400), randint(100, 400)),
            Point(randint(200, 400), randint(200, 400)),
        )

        # Print rectangle coordinates
        print(
            "Rectangle Coordinates: ",
            gui_rectangle.point_a.x,
            ",",
            gui_rectangle.point_a.y,
            "and",
            gui_rectangle.point_b.x,
            ",",
            gui_rectangle.point_b.y,
        )

        # Get point and area from user
        user_gui_point = GUIPoint(float(input("Guess x: ")), float(input("Guess y: ")))
        user_area = float(input("Guess rectangle area: "))

        fls_in_rct = user_gui_point.falls_in_rectangle(gui_rectangle)

        # Print out the game result
        print(
            "Your point was inside rectangle: ",
            fls_in_rct,
        )
        print("Your area was off by: ", gui_rectangle.area - user_area)

        gui_rectangle.draw(canvas=myturtle)
        user_gui_point.draw(canvas=myturtle, color="green" if fls_in_rct else "red")

        if input("Retry again: y/n: ") == "y":
            myturtle.clear()
            myturtle.penup()
            myturtle.goto(0, 0)
        else:
            print("Game exited")
            break


if __name__ == "__main__":
    main()
