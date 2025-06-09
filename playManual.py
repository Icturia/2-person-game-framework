from gat import Game
import numpy as np 

g = Game()
while g.win == None:
    g.printBoard()
    start = input("Please enter start square: ")
    end = input("Please enter end square: ")
    height = input("Please enter amount of soldiers you want to use: ")
    print(g.setMove(start, end, height))
    print(g.validMove())
    if g.valid:
        g.doMove()
    else: 
        print("Please enter a valid move.")
    g.determinateWinner()
print("Game finished, win: ", g.win)