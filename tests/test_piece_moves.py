import itertools
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import chess  # noqa: E402

from piece_moves import legal_moves_from, reach, reach_squares  # noqa: E402


class EmptyBoardReach(unittest.TestCase):
    def test_known_counts(self):
        self.assertEqual(reach("N", "a1"), 2)
        self.assertEqual(reach("N", "d4"), 8)
        self.assertEqual(reach("N", "b1"), 3)
        self.assertEqual(reach("R", "a1"), 14)
        self.assertEqual(reach("R", "e5"), 14)  # a rook always has 14
        self.assertEqual(reach("B", "a1"), 7)
        self.assertEqual(reach("B", "d4"), 13)
        self.assertEqual(reach("Q", "d4"), 27)
        self.assertEqual(reach("Q", "a1"), 21)
        self.assertEqual(reach("K", "h8"), 3)
        self.assertEqual(reach("K", "e4"), 8)
        self.assertEqual(reach_squares("P", "e2"), ["e3", "e4"])
        self.assertEqual(reach_squares("p", "e7"), ["e5", "e6"])
        self.assertEqual(reach_squares("P", "e3"), ["e4"])

    def test_pawn_on_impossible_rank(self):
        for sq in ("e1", "e8"):
            with self.assertRaises(ValueError):
                reach("P", sq)

    def test_matches_python_chess_attacks_on_empty_board(self):
        types = {"N": chess.KNIGHT, "B": chess.BISHOP, "R": chess.ROOK, "Q": chess.QUEEN, "K": chess.KING}
        for (p, t), sq in itertools.product(types.items(), chess.SQUARES):
            board = chess.Board(None)
            board.set_piece_at(sq, chess.Piece(t, chess.WHITE))
            expected = sorted(chess.square_name(s) for s in board.attacks(sq))
            self.assertEqual(reach_squares(p, chess.square_name(sq)), expected, (p, sq))

    def test_board_wide_totals(self):
        totals = {p: sum(reach(p, chess.square_name(s)) for s in chess.SQUARES) for p in "NBRQK"}
        self.assertEqual(totals, {"N": 336, "B": 560, "R": 896, "Q": 1456, "K": 420})


class RealPositions(unittest.TestCase):
    START = chess.STARTING_FEN

    def test_start_position(self):
        self.assertEqual(legal_moves_from(self.START, "g1"), ["Nf3", "Nh3"])
        self.assertEqual(legal_moves_from(self.START, "e2"), ["e3", "e4"])
        self.assertEqual(legal_moves_from(self.START, "d1"), [])

    def test_pinned_knight_has_no_moves(self):
        # 1.e4 e5 2.Nf3 Nc6 3.Bb5 d6 - the c6 knight is pinned to the e8 king
        fen = "r1bqkbnr/ppp2ppp/2np4/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 0 4"
        board = chess.Board(fen)
        board.push_san("O-O")
        self.assertEqual(legal_moves_from(board.fen(), "c6"), [])

    def test_castling_and_en_passant_included(self):
        self.assertIn("O-O", legal_moves_from("r1bqkbnr/pppp1ppp/2n5/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4", "e1"))
        ep = "rnbqkbnr/ppp1p1pp/8/3pPp2/8/8/PPPP1PPP/RNBQKBNR w KQkq f6 0 3"
        self.assertEqual(legal_moves_from(ep, "e5"), ["e6", "exf6"])

    def test_wrong_side_or_empty(self):
        with self.assertRaises(ValueError):
            legal_moves_from(self.START, "e4")
        with self.assertRaises(ValueError):
            legal_moves_from(self.START, "e7")


if __name__ == "__main__":
    unittest.main()
