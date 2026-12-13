"""Count how many squares a chess piece can move to from a given square.

Two questions, two functions:

* ``reach(piece, square)``  - empty board: how far a piece's movement
  pattern reaches from a square (the classic "knight on a1 has 2 moves,
  knight on d4 has 8" table).
* ``legal_moves_from(fen, square)`` - a real position: the legal moves of
  the piece standing on ``square`` (pins, checks, blocking pieces,
  castling and en passant included). Needs python-chess.

Standard library for ``reach``; python-chess >= 1.0 for ``legal_moves_from``.
"""
from __future__ import annotations

FILES = "abcdefgh"
KNIGHT = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]
KING = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
ROOK_DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]
BISHOP_DIRS = [(1, 1), (1, -1), (-1, 1), (-1, -1)]


def parse(square: str) -> tuple[int, int]:
    s = square.strip().lower()
    if len(s) != 2 or s[0] not in FILES or s[1] not in "12345678":
        raise ValueError(f"not a square: {square!r}")
    return FILES.index(s[0]), int(s[1]) - 1


def name(f: int, r: int) -> str:
    return f"{FILES[f]}{r + 1}"


def _on(f: int, r: int) -> bool:
    return 0 <= f < 8 and 0 <= r < 8


def reach_squares(piece: str, square: str) -> list[str]:
    """Target squares on an EMPTY board. piece: K Q R B N P (white) / p (black pawn).

    Pawns: forward pushes only (captures need an enemy piece), double push
    from the start rank. A pawn on its last rank cannot exist, so it raises.
    """
    f, r = parse(square)
    out: list[tuple[int, int]] = []
    p = piece.strip()
    if p.upper() == "N":
        out = [(f + df, r + dr) for df, dr in KNIGHT]
    elif p.upper() == "K":
        out = [(f + df, r + dr) for df, dr in KING]
    elif p.upper() in "RBQ":
        dirs = {"R": ROOK_DIRS, "B": BISHOP_DIRS, "Q": ROOK_DIRS + BISHOP_DIRS}[p.upper()]
        for df, dr in dirs:
            x, y = f + df, r + dr
            while _on(x, y):
                out.append((x, y))
                x, y = x + df, y + dr
    elif p in ("P", "p"):
        step, start, last = (1, 1, 7) if p == "P" else (-1, 6, 0)
        back = 0 if p == "P" else 7
        if r in (last, back):
            raise ValueError(f"a pawn can never stand on {square}")
        out = [(f, r + step)]
        if r == start:
            out.append((f, r + 2 * step))
    else:
        raise ValueError(f"unknown piece {piece!r}")
    return sorted(name(x, y) for x, y in out if _on(x, y))


def reach(piece: str, square: str) -> int:
    return len(reach_squares(piece, square))


def reach_table(piece: str) -> str:
    """8x8 text table of reach counts, rank 8 on top."""
    rows = []
    for r in range(7, -1, -1):
        cells = []
        for f in range(8):
            try:
                cells.append(f"{reach(piece, name(f, r)):2d}")
            except ValueError:
                cells.append(" -")
        rows.append(f"{r + 1} " + " ".join(cells))
    rows.append("   " + "  ".join(FILES))
    return "\n".join(rows)


def legal_moves_from(fen: str, square: str) -> list[str]:
    """SAN of every legal move by the piece on `square` in position `fen`."""
    import chess

    board = chess.Board(fen)
    sq = chess.parse_square(square.lower())
    piece = board.piece_at(sq)
    if piece is None:
        raise ValueError(f"no piece on {square}")
    if piece.color != board.turn:
        raise ValueError(f"{square} holds a {'white' if piece.color else 'black'} piece but it is not that side's move")
    return sorted(board.san(m) for m in board.legal_moves if m.from_square == sq)


if __name__ == "__main__":
    import sys

    if len(sys.argv) == 3:  # piece square
        sq = reach_squares(sys.argv[1], sys.argv[2])
        print(f"{sys.argv[1]} on {sys.argv[2]}: {len(sq)} squares -> {' '.join(sq)}")
    elif len(sys.argv) == 4 and sys.argv[1] == "fen":
        moves = legal_moves_from(sys.argv[2], sys.argv[3])
        print(f"{sys.argv[3]}: {len(moves)} legal moves -> {' '.join(moves)}")
    else:
        for p in "NBRQK":
            print(f"{p} reach on an empty board:\n{reach_table(p)}\n")
