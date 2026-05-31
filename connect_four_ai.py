import math
import random

ROWS = 6
COLUMNS = 7
PLAYER = "X"
AI = "O"
EMPTY = "."


def create_board():
    return [[EMPTY for _ in range(COLUMNS)] for _ in range(ROWS)]


def print_board(board):
    print("\n" + " ".join(str(i + 1) for i in range(COLUMNS)))
    for row in board:
        print(" ".join(row))
    print()


def valid_moves(board):
    return [c for c in range(COLUMNS) if board[0][c] == EMPTY]


def make_move(board, column, piece):
    for row in range(ROWS - 1, -1, -1):
        if board[row][column] == EMPTY:
            board[row][column] = piece
            return True
    return False


def undo_move(board, column):
    for row in range(ROWS):
        if board[row][column] != EMPTY:
            board[row][column] = EMPTY
            return True
    return False


def is_winner(board, piece):
    # horizontal
    for r in range(ROWS):
        for c in range(COLUMNS - 3):
            if all(board[r][c + i] == piece for i in range(4)):
                return True

    # vertical
    for c in range(COLUMNS):
        for r in range(ROWS - 3):
            if all(board[r + i][c] == piece for i in range(4)):
                return True

    # diagonal down-right
    for r in range(ROWS - 3):
        for c in range(COLUMNS - 3):
            if all(board[r + i][c + i] == piece for i in range(4)):
                return True

    # diagonal up-right
    for r in range(3, ROWS):
        for c in range(COLUMNS - 3):
            if all(board[r - i][c + i] == piece for i in range(4)):
                return True

    return False


def is_draw(board):
    return all(board[0][c] != EMPTY for c in range(COLUMNS))


def score_window(window, piece):
    score = 0
    opp_piece = PLAYER if piece == AI else AI
    if window.count(piece) == 4:
        score += 100
    elif window.count(piece) == 3 and window.count(EMPTY) == 1:
        score += 5
    elif window.count(piece) == 2 and window.count(EMPTY) == 2:
        score += 2
    if window.count(opp_piece) == 3 and window.count(EMPTY) == 1:
        score -= 4
    return score


def evaluate_board(board, piece):
    score = 0
    center_column = [board[r][COLUMNS // 2] for r in range(ROWS)]
    score += center_column.count(piece) * 3

    # Horizontal score
    for r in range(ROWS):
        row_array = board[r]
        for c in range(COLUMNS - 3):
            window = row_array[c:c + 4]
            score += score_window(window, piece)

    # Vertical score
    for c in range(COLUMNS):
        col_array = [board[r][c] for r in range(ROWS)]
        for r in range(ROWS - 3):
            window = col_array[r:r + 4]
            score += score_window(window, piece)

    # Positive diagonal
    for r in range(ROWS - 3):
        for c in range(COLUMNS - 3):
            window = [board[r + i][c + i] for i in range(4)]
            score += score_window(window, piece)

    # Negative diagonal
    for r in range(3, ROWS):
        for c in range(COLUMNS - 3):
            window = [board[r - i][c + i] for i in range(4)]
            score += score_window(window, piece)

    return score


def minimax(board, depth, alpha, beta, maximizing_player):
    valid_columns = valid_moves(board)
    terminal = is_winner(board, PLAYER) or is_winner(board, AI) or is_draw(board)
    if depth == 0 or terminal:
        if terminal:
            if is_winner(board, AI):
                return (None, 100000000000000)
            elif is_winner(board, PLAYER):
                return (None, -100000000000000)
            else:
                return (None, 0)
        else:
            return (None, evaluate_board(board, AI))

    if maximizing_player:
        value = -math.inf
        chosen_column = random.choice(valid_columns)
        for column in valid_columns:
            make_move(board, column, AI)
            new_score = minimax(board, depth - 1, alpha, beta, False)[1]
            undo_move(board, column)
            if new_score > value:
                value = new_score
                chosen_column = column
            alpha = max(alpha, value)
            if alpha >= beta:
                break
        return chosen_column, value
    else:
        value = math.inf
        chosen_column = random.choice(valid_columns)
        for column in valid_columns:
            make_move(board, column, PLAYER)
            new_score = minimax(board, depth - 1, alpha, beta, True)[1]
            undo_move(board, column)
            if new_score < value:
                value = new_score
                chosen_column = column
            beta = min(beta, value)
            if alpha >= beta:
                break
        return chosen_column, value


def get_player_move(board):
    while True:
        try:
            column = int(input(f"Choose a column (1-{COLUMNS}): ")) - 1
            if column not in range(COLUMNS):
                print("Invalid column. Try again.")
            elif board[0][column] != EMPTY:
                print("That column is full. Try another one.")
            else:
                return column
        except ValueError:
            print("Please enter a number.")


def main():
    board = create_board()
    print("Connect Four vs AI")
    print("You are X, AI is O.")
    print_board(board)

    while True:
        column = get_player_move(board)
        make_move(board, column, PLAYER)
        print_board(board)
        if is_winner(board, PLAYER):
            print("You win! Great job.")
            break
        if is_draw(board):
            print("It's a draw.")
            break

        print("AI is thinking...")
        column, _ = minimax(board, 5, -math.inf, math.inf, True)
        make_move(board, column, AI)
        print_board(board)

        if is_winner(board, AI):
            print("AI wins. Try again!")
            break
        if is_draw(board):
            print("It's a draw.")
            break

if __name__ == "__main__":
    main()
