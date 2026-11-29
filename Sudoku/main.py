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
    '641895732',
    '462539871',
    '385721649',
    '197468253',
    '256187394',
    '913246587',
    '874953126',
]
is_given = [[board[r][c] != "-" for c in range(9)] for r in range(9)]
cells = [[None] * 9 for _ in range(9)]
a=0
for r in range(9):
    for c in range(9):
        value = board[r][c]
        is_default_value = value != "-"

        cell = Entry(
            grid,
            width=2,
            font=("Arial", 24),
            justify= 'center',
            bg="white",
            readonlybackground= 'lightgray'
        )
        bg_color = cell.cget('bg')
        cell.grid(row=r, column=c, ipady=4)

        if is_default_value:
            cell.insert(0, value)
            cell.config(state="readonly")
        cells[r][c] = cell
def check():
    wrong = empty = 0
    for r in range(9):
        for c in range(9):
            if is_given[r][c]:
                continue
            value = cells[r][c].get()
            if value == '':
                cells[r][c].config(bg = 'white')
                empty +=1
            elif value == solutions[r][c]:
                cells[r][c].config(bg = 'lightgreen')
            else:
                cells[r][c].config(bg = 'salmon')
                wrong += 1
                if wrong == 0 and empty ==0:
                    l.config(text='You Win', fg = 'lightgreen')
                else:
                    l.config(text='Try again', fg = 'orange')
button = Button(window, text='Check', command= check)
button.pack(padx=10)
l = Label(window, text= '')
l.pack(padx = 10)
window.mainloop()

print("saharsh is a bum and Prajval the goat typed all of this code that you are seeing right here")