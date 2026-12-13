# piece-move-counter

Count how many squares a chess piece can move to from any square, two ways:

1. **Empty board** (`reach`): the movement pattern alone. Knight on a1 = 2, knight on d4 = 8, rook anywhere = 14, queen on d4 = 27.
2. **Real position** (`legal_moves_from`): the legal moves of the piece on one square of a FEN, with blockers, pins, checks, castling and en passant handled by [python-chess](https://github.com/niklasf/python-chess).

The empty-board numbers explain the usual beginner advice ("a knight on the rim is dim", "bishops like long diagonals") with arithmetic. The position function shows why those numbers are only a ceiling: a pinned knight in the centre can have zero moves.

I built ChessMoveCalc and wrote this as a companion to its plain-English guide on [how each chess piece moves](https://chessmovecalc.com/blog/how-chess-pieces-move/); the repo is the code side of the same rules.

## Install and test

```
pip install chess        # only needed for legal_moves_from and the tests
python -m unittest discover -s tests -v
```

Real test output (Python 3.13, python-chess 2.0.0):

```
test_board_wide_totals ... ok
test_known_counts ... ok
test_matches_python_chess_attacks_on_empty_board ... ok
test_pawn_on_impossible_rank ... ok
test_castling_and_en_passant_included ... ok
test_pinned_knight_has_no_moves ... ok
test_start_position ... ok
test_wrong_side_or_empty ... ok
----------------------------------------------------------------------
Ran 8 tests in 0.004s

OK
```

`test_matches_python_chess_attacks_on_empty_board` checks all 5 piece types on all 64 squares (320 cases) against `chess.Board.attacks()`.

## Command line

```
$ python piece_moves.py N g1
N on g1: 3 squares -> e2 f3 h3

$ python piece_moves.py Q d4
Q on d4: 27 squares -> a1 a4 a7 b2 b4 b6 c3 c4 c5 d1 d2 d3 d5 d6 d7 d8 e3 e4 e5 f2 f4 f6 g1 g4 g7 h4 h8

$ python piece_moves.py fen "rnbqkbnr/ppp1p1pp/8/3pPp2/8/8/PPPP1PPP/RNBQKBNR w KQkq f6 0 3" e5
e5: 2 legal moves -> e6 exf6

$ python piece_moves.py fen "r1bqk2r/ppp2ppp/2np1n2/1B2p3/4P3/2NP1N2/PPP2PPP/R1BQK2R b KQkq - 0 5" c6
c6: 0 legal moves ->
```

The last one is a Ruy Lopez position where the c6 knight is pinned by the b5 bishop to the e8 king: on an empty board it would reach 8 squares, here it has none.

With no arguments it prints a reach table for each piece. Knight and bishop:

```
N reach on an empty board:          B reach on an empty board:
8  2  3  4  4  4  4  3  2           8  7  7  7  7  7  7  7  7
7  3  4  6  6  6  6  4  3           7  7  9  9  9  9  9  9  7
6  4  6  8  8  8  8  6  4           6  7  9 11 11 11 11  9  7
5  4  6  8  8  8  8  6  4           5  7  9 11 13 13 11  9  7
4  4  6  8  8  8  8  6  4           4  7  9 11 13 13 11  9  7
3  4  6  8  8  8  8  6  4           3  7  9 11 11 11 11  9  7
2  3  4  6  6  6  6  4  3           2  7  9  9  9  9  9  9  7
1  2  3  4  4  4  4  3  2           1  7  7  7  7  7  7  7  7
   a  b  c  d  e  f  g  h              a  b  c  d  e  f  g  h
```

## Summary numbers

| Piece | Min (square) | Max (square) | Sum over 64 squares |
|---|---|---|---|
| Knight | 2 (corners) | 8 (c3-f6 block) | 336 |
| Bishop | 7 (edges) | 13 (d4, e4, d5, e5) | 560 |
| Rook | 14 | 14 | 896 |
| Queen | 21 (edges) | 27 (centre) | 1456 |
| King | 3 (corners) | 8 (not on an edge) | 420 |

The rook is the only piece whose mobility does not depend on where it stands on an empty board, and the queen is exactly rook + bishop (14 + 13 = 27 on d4). Pawns are left out of the table on purpose: their moves depend on the colour, the start rank and on enemy pieces to capture.

## License

MIT
