from src.minesweeper import MineSweeper
import pygame
import time
from pyDatalog import pyDatalog

pyDatalog.create_terms('NR, NC, R, C, N, Z, M')
pyDatalog.create_terms('Neighbor, Revealed, Flagged, Clue, Safes, Mines, Unrevealed_Count, Mine_Counts, NotRevealed, NoFlag, NoRev')
Safes(NR, NC) <= Clue(R, C, N) & Mine_Counts(R, C, Z) & (Z == N) & Neighbor(R, C, NR, NC) & NoFlag(NR, NC) & NoRev(NR, NC)
Mines(NR, NC) <= Clue(R, C, N) & Unrevealed_Count(R, C, Z) & Mine_Counts(R, C, M) & (N == M + Z) & Neighbor(R, C, NR, NC) & NoFlag(NR, NC) & NoRev(NR, NC)
NotRevealed(R, C) <= NoFlag(R, C) & NoRev(R, C)

def prolog_solver(game):
    for r in range(game.rows):
        for c in range(game.cols):
            temp = 8
            +Flagged(r, c)
            -Flagged(r, c)
            +NoFlag(r, c)
            +NoRev(r, c)
            +Mine_Counts(r, c, 0)
            if (r == 0 and c ==0) or (r == 0 and c == game.cols - 1) or (r == game.rows - 1 and c ==0) or (r == game.rows - 1 and c == game.cols - 1):
                temp = 3
            elif r == 0 or r == game.rows - 1 or c == 0 or c == game.cols - 1:
                temp = 5
            +Unrevealed_Count(r, c, temp)

    for r in range(game.rows):
        for c in range(game.cols):
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < game.rows and 0 <= nc < game.cols:
                        +Neighbor(r, c, nr, nc)

    start_r, start_c = game.get_start_pos()
    +Revealed(start_r, start_c)
    +Clue(start_r, start_c, 0)
    -NoRev(start_r, start_c)
    for nr, nc in Neighbor(start_r, start_c, NR, NC):
        unrev_count = Unrevealed_Count(nr, nc, Z)
        -Unrevealed_Count(nr, nc, unrev_count[0][0])
        +Unrevealed_Count(nr, nc, unrev_count[0][0] - 1)

    running = True
    last_progress = 0
    no_progress_count = 0

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                return

        game.render()
        pygame.time.wait(50)

        if game.game_over:
            print("Game Over!")
            time.sleep(3)
            break

        # بررسی پیشرفت
        current_progress = game._revealed_count + game._flags_placed
        if current_progress == last_progress:
            no_progress_count += 1
        else:
            no_progress_count = 0
            last_progress = current_progress

        safe_cells = set(Safes(NR, NC))
        safe_count = len(safe_cells)
        for (r1, c1) in safe_cells:
            clue = game.reveal(r1, c1)
            +Revealed(r1, c1)
            +Clue(r1, c1, clue)
            -NoRev(r1, c1)
            for nr, nc in Neighbor(r1, c1, NR, NC):
                unrev_count = Unrevealed_Count(nr, nc, Z)
                -Unrevealed_Count(nr, nc, unrev_count[0][0])
                +Unrevealed_Count(nr, nc, unrev_count[0][0] - 1)
            print(f"   فاش شد ({r1}, {c1}) -> سرنخ: {clue}")
            time.sleep(0.03)

        mine_cells = set(Mines(NR, NC))
        mine_count = len(mine_cells)
        for (r1, c1) in mine_cells:
            game.flag(r1, c1)
            +Flagged(r1, c1)
            -NoFlag(r1, c1)
            -NoRev(r1, c1)
            for nr, nc in Neighbor(r1, c1, NR, NC):
                count_mine = Mine_Counts(nr, nc, Z)
                -Mine_Counts(nr, nc, count_mine[0][0])
                +Mine_Counts(nr, nc, count_mine[0][0] + 1)
                unrev_count = Unrevealed_Count(nr, nc, Z)
                -Unrevealed_Count(nr, nc, unrev_count[0][0])
                +Unrevealed_Count(nr, nc, unrev_count[0][0] - 1)
            print(f"   پرچم گذاشته شد ({r1}, {c1})")
            time.sleep(0.03)

        print(f"سلول‌های امن یافت شده: {len(safe_cells)}")
        print(f"سلول‌های مین یافت شده: {len(mine_cells)}")

        # اگر هیچ حرکت منطقی نداریم
        if safe_count == 0 and mine_count == 0:
            if no_progress_count > 5:
                print("\n  هیچ حرکت منطقی قطعی وجود ندارد!")
                print("در اینجا نیاز به حدس زدن است...")
                # می‌توانیم یک استراتژی حدس زدن اضافه کنیم
                hidden_cells = list(NotRevealed(R, C))

                if hidden_cells:
                    import random
                    guess_r, guess_c = random.choice(hidden_cells)
                    print(f"حدس زدن روی ({guess_r}, {guess_c})...")
                    clue = game.reveal(guess_r, guess_c)
                    +Revealed(guess_r, guess_c)
                    +Clue(guess_r, guess_c, clue)
                    -NoRev(guess_r, guess_c)
                    for nr, nc in Neighbor(guess_r, guess_c, NR, NC):
                        unrev_count = Unrevealed_Count(nr, nc, Z)
                        -Unrevealed_Count(nr, nc, unrev_count[0][0])
                        +Unrevealed_Count(nr, nc, unrev_count[0][0] - 1)
                    time.sleep(0.2)
                else:
                    break
            continue

        game.render()

if __name__ == "__main__":
    ms = MineSweeper(rows=9, cols=9, mines=9, seed=99, auto_flood_fill=False)
    # ms = MineSweeper(rows=15, cols=15, mines=35, seed=42, auto_flood_fill=False)
    # ms = MineSweeper(rows=20, cols=20, mines=75, seed=123, auto_flood_fill=False)
    # ms = MineSweeper(rows=45, cols=80, mines=200, seed=-1, auto_flood_fill=False)
    prolog_solver(ms)