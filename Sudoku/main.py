from tkinter import *

window = Tk()
window.title("Prajval's awesome coding skills with help from saharsh but it was very minor so PRAJVAL KANAGALA DID ALL THE WORK FOR THIS AMAZING SUKODU!!!!!!! HOPE YOU ENJOY-PRAJVAL AND COMPANY!")

grid = Frame(window)
grid.pack(padx =10, pady = 10)
wrong = empty =0
board = [
    "5-9---4--",
    "7-83-49--",
    "6-1---73-",
    "4625-----",
    "38572-649",
    "1-74-82--",
    "2--1----4",
    "--3-4--87",
    "-7--53--6"
]

solutions =[
    '539672418',
    '728314965',
    '624895732',
    '462539871',
    '385721649',
    '197468253',
    '256187394',
    '913246587',
    '874953126',
]

for r in range(9):
    for c in range(9):
        value = board[r][c]
        is_default_value = value != "-"

        cell = Entry(
            grid,
            width=5,
            font=("Arial", 31),
            bg="lightgray" if is_default_value else "white",
            
        )
        bg_color = cell.cget('bg')
        cell.config(state= 'readonly' if bg_color == 'lightgray' else 'normal')
        cell.config(fg = 'black' if cell.state== 'readonly' else fg = 'black')
        cell.grid(row=r, column=c)

        if is_default_value:
            cell.insert(0, value)
        cell.grid(row=r, column=c)



window.mainloop()