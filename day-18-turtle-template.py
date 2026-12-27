# from turtle import turtles,color,Screen,Turtle
# import os
# import prettytable


# my_turtlr=Turtle()

# my_turtlr.shape("turtle")
# my_turtlr.color("red")
# screen=Screen()

# print(my_turtlr)
# print(my_turtlr.pos())
# my_turtlr.forward(100)
# my_turtlr.fd(120)
# screen.exitonclick()
from prettytable import PrettyTable
mytable=PrettyTable()
mytable.add_column("names",['nouman','asad','faizan','asas'])
mytable.add_column("city",['mailsi','mailsi','fatehpur','jampur'])
print(mytable)
