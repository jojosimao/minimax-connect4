import math
import copy

ROW_COUNT = 6
COLUMN_COUNT = 7

EMPTY = 0
PLAYER_PIECE = 1
AI_PIECE = 2

WINDOW_LENGTH = 4

def create_board():
    """Cria a matriz inicial do tabuleiro (6 linhas por 7 colunas) preenchida com zeros."""
    board = [[EMPTY for _ in range(COLUMN_COUNT)] for _ in range(ROW_COUNT)]
    return board

def drop_piece(board, row, col, piece):
    """Insere a peça no tabuleiro na posição especificada."""
    board[row][col] = piece

def is_valid_location(board, col):
    """Verifica se a coluna escolhida ainda tem espaço no topo."""
    return board[0][col] == EMPTY

def get_next_open_row(board, col):
    """Retorna o índice da linha mais abaixo disponível na coluna."""
    for r in range(ROW_COUNT-1, -1, -1):
        if board[r][col] == EMPTY:
            return r

def print_board(board):
    """Imprime o tabuleiro no terminal com formatação simples."""
    print("\n  0   1   2   3   4   5   6")
    print("-----------------------------")
    for r in range(ROW_COUNT):
        row_str = "|"
        for c in range(COLUMN_COUNT):
            if board[r][c] == EMPTY:
                row_str += "   |"
            elif board[r][c] == PLAYER_PIECE:
                row_str += " X |"
            elif board[r][c] == AI_PIECE:
                row_str += " O |"
        print(row_str)
        print("-----------------------------")
    print()

def winning_move(board, piece):
    """Verifica se há uma vitória (4 peças seguidas) para a peça informada."""
    # Checa posições horizontais
    for c in range(COLUMN_COUNT-3):
        for r in range(ROW_COUNT):
            if board[r][c] == piece and board[r][c+1] == piece and board[r][c+2] == piece and board[r][c+3] == piece:
                return True

    # Checa posições verticais
    for c in range(COLUMN_COUNT):
        for r in range(ROW_COUNT-3):
            if board[r][c] == piece and board[r+1][c] == piece and board[r+2][c] == piece and board[r+3][c] == piece:
                return True

    # Checa diagonais (inclinação positiva)
    for c in range(COLUMN_COUNT-3):
        for r in range(ROW_COUNT-3):
            if board[r][c] == piece and board[r+1][c+1] == piece and board[r+2][c+2] == piece and board[r+3][c+3] == piece:
                return True

    # Checa diagonais (inclinação negativa)
    for c in range(COLUMN_COUNT-3):
        for r in range(3, ROW_COUNT):
            if board[r][c] == piece and board[r-1][c+1] == piece and board[r-2][c+2] == piece and board[r-3][c+3] == piece:
                return True
                
    return False

def evaluate_window(window, piece):
    """Calcula uma pontuação (Heurística) para uma janela de 4 células."""
    score = 0
    opp_piece = PLAYER_PIECE
    if piece == PLAYER_PIECE:
        opp_piece = AI_PIECE

    if window.count(piece) == 4:
        score += 100
    elif window.count(piece) == 3 and window.count(EMPTY) == 1:
        score += 5
    elif window.count(piece) == 2 and window.count(EMPTY) == 2:
        score += 2

    # Prioriza o bloqueio: se o oponente tiver 3 peças alinhadas com espaço aberto
    if window.count(opp_piece) == 3 and window.count(EMPTY) == 1:
        score -= 80

    return score

def score_position(board, piece):
    """Calcula a pontuação de todo o tabuleiro avaliando janelas de 4."""
    score = 0

    # Prioriza o controle do centro do tabuleiro
    center_array = [int(board[r][COLUMN_COUNT//2]) for r in range(ROW_COUNT)]
    center_count = center_array.count(piece)
    score += center_count * 3

    # Pontuação Horizontal
    for r in range(ROW_COUNT):
        row_array = [int(board[r][c]) for c in range(COLUMN_COUNT)]
        for c in range(COLUMN_COUNT-3):
            window = row_array[c:c+WINDOW_LENGTH]
            score += evaluate_window(window, piece)

    # Pontuação Vertical
    for c in range(COLUMN_COUNT):
        col_array = [int(board[r][c]) for r in range(ROW_COUNT)]
        for r in range(ROW_COUNT-3):
            window = col_array[r:r+WINDOW_LENGTH]
            score += evaluate_window(window, piece)

    # Pontuação Diagonal Positiva
    for r in range(ROW_COUNT-3):
        for c in range(COLUMN_COUNT-3):
            window = [board[r+i][c+i] for i in range(WINDOW_LENGTH)]
            score += evaluate_window(window, piece)

    # Pontuação Diagonal Negativa
    for r in range(ROW_COUNT-3):
        for c in range(COLUMN_COUNT-3):
            window = [board[r+3-i][c+i] for i in range(WINDOW_LENGTH)]
            score += evaluate_window(window, piece)

    return score

def is_terminal_node(board):
    """Verifica se o jogo terminou (vitória de alguém ou tabuleiro cheio)."""
    return winning_move(board, PLAYER_PIECE) or winning_move(board, AI_PIECE) or len(get_valid_locations(board)) == 0

def get_valid_locations(board):
    """Retorna uma lista de colunas que ainda podem receber peças."""
    valid_locations = []
    for col in range(COLUMN_COUNT):
        if is_valid_location(board, col):
            valid_locations.append(col)
    return valid_locations

def minimax(board, depth, alpha, beta, maximizingPlayer):
    """
    Algoritmo Minimax com Poda Alfa-Beta e Limite de Profundidade.
    Retorna a melhor coluna para jogar e a pontuação calculada.
    """
    valid_locations = get_valid_locations(board)
    is_terminal = is_terminal_node(board)
    
    # Condição de parada (efeito horizonte ou nó folha/terminal)
    if depth == 0 or is_terminal:
        if is_terminal:
            if winning_move(board, AI_PIECE):
                return (None, 100000000000000) # IA ganha
            elif winning_move(board, PLAYER_PIECE):
                return (None, -100000000000000) # Jogador ganha (pior cenário para a IA)
            else:
                return (None, 0) # Empate
        else: # Limitou a profundidade, usa a função Heurística
            return (None, score_position(board, AI_PIECE))
            
    if maximizingPlayer: # MAX (IA)
        value = -math.inf
        # Inicializa a coluna padrão como alguma que seja válida
        column = valid_locations[math.floor(len(valid_locations)/2)] if valid_locations else None
        
        for col in valid_locations:
            row = get_next_open_row(board, col)
            # Simula a jogada copiando o estado
            b_copy = copy.deepcopy(board)
            drop_piece(b_copy, row, col, AI_PIECE)
            
            # Chama recursivamente para o MIN
            new_score = minimax(b_copy, depth-1, alpha, beta, False)[1]
            
            if new_score > value:
                value = new_score
                column = col
            
            # Poda Alfa-Beta
            alpha = max(alpha, value)
            if alpha >= beta:
                break # Poda o resto da ramificação (Beta cut-off)
                
        return column, value

    else: # MIN (Jogador Oponente)
        value = math.inf
        column = valid_locations[math.floor(len(valid_locations)/2)] if valid_locations else None
        
        for col in valid_locations:
            row = get_next_open_row(board, col)
            b_copy = copy.deepcopy(board)
            drop_piece(b_copy, row, col, PLAYER_PIECE)
            
            # Chama recursivamente para o MAX
            new_score = minimax(b_copy, depth-1, alpha, beta, True)[1]
            
            if new_score < value:
                value = new_score
                column = col
            
            # Poda Alfa-Beta
            beta = min(beta, value)
            if alpha >= beta:
                break # Poda o resto da ramificação (Alpha cut-off)
                
        return column, value

def main():
    board = create_board()
    print_board(board)
    game_over = False

    # Define quem começa: 0 para o Humano, 1 para a IA
    turn = 0 

    print("Bem-vindo ao Connect 4! Você é o X (Jogador) e a IA é o O.")

    while not game_over:
        if turn == 0:
            # Entrada do Jogador Humano
            valid_input = False
            while not valid_input:
                try:
                    col_str = input("Sua vez. Escolha uma coluna (0-6): ")
                    col = int(col_str)
                    if 0 <= col <= 6:
                        if is_valid_location(board, col):
                            valid_input = True
                        else:
                            print("Coluna cheia. Tente outra.")
                    else:
                        print("Por favor, digite um número entre 0 e 6.")
                except ValueError:
                    print("Entrada inválida. Digite um número inteiro.")

            row = get_next_open_row(board, col)
            drop_piece(board, row, col, PLAYER_PIECE)

            if winning_move(board, PLAYER_PIECE):
                print_board(board)
                print("PARABÉNS! Você venceu!")
                game_over = True

            turn += 1
            turn = turn % 2

        else:
            # Vez da Inteligência Artificial
            print("\nTurno da IA (processando ramificações...)")
            
            # O Limite de Profundidade é definido aqui (e.g., 5 jogadas à frente para lidar com a explosão combinatória)
            col, minimax_score = minimax(board, 5, -math.inf, math.inf, True)

            if col is not None:
                row = get_next_open_row(board, col)
                drop_piece(board, row, col, AI_PIECE)
                print(f"IA escolheu a coluna {col}.")

                if winning_move(board, AI_PIECE):
                    print_board(board)
                    print("A IA VENCEU!")
                    game_over = True

            turn += 1
            turn = turn % 2

        if not game_over:
            print_board(board)
            if len(get_valid_locations(board)) == 0:
                print("EMPATE!")
                game_over = True

if __name__ == '__main__':
    main()
