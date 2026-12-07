"""Draws the diagrams of the week 11 lecture (stacks, queues, trees, graphs, graph search).

Run with:  python make_figures.py
It saves the PNG files next to this script:
  stack.png               slides "Stacks", "Time Complexity of push() and pop()" (with Python values)
  queue.png               slides "Queues", "Time Complexity of enqueue() and dequeue()" (with Python values)
  book_stack.png          slide "Stacks" (analogy: a pile of books)
  people_queue.png        slide "Queues" (analogy: people waiting at a counter)
  tree_terms_1-6.png      slide "Tree Terminology" (six steps, stacked)
  graph_terms_1-4.png     slide "Graph Terminology" (four steps, stacked)
  graph.png               slide "Building the Example Graph"
  social_1-3.png          slide "Example: Friends and Followers" (made up; three steps, stacked)
  shortest_path_0.png     slide "Shortest Path: Your Turn" (start and end marked)
  shortest_path_1.png     slide "Shortest Path: Answer" (path highlighted)
  bfs_order.png           slide "Breadth-First vs. Depth-First Search"
  dfs_order.png           slide "Breadth-First vs. Depth-First Search"
The example graph is the one built in the code on the slides (EDGES below); change it in both places.
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle, FancyBboxPatch

# Colours of the lecture slides (as in weeks 9 and 10)
GREEN, GREEN_MID, GREEN_TINT = "#4f6e51", "#7cb083", "#e3ede4"
CLAY, CLAY_TINT = "#b0603a", "#f7efe6"
TEXT, SECONDARY, GREY, GREY_TINT, BACKGROUND = "#212121", "#5f5f5f", "#858585", "#eeeeee", "#fafafa"
plt.rcParams.update({"font.family": "sans-serif",
                     "font.sans-serif": ["Helvetica Neue", "Arial", "DejaVu Sans"],
                     "font.size": 13})
HERE = Path(__file__).parent
R = 0.42   # node radius

# The example graph of the lecture (same edges as in the code on the slides)
EDGES = [(0, 1), (0, 2), (0, 3), (2, 6), (3, 6), (4, 0), (4, 1), (4, 7), (5, 1), (5, 2),
         (6, 5), (6, 7), (6, 8), (7, 2), (7, 5), (8, 3)]
GRAPH_POS = {0: (8.4, 6.4), 1: (6.8, 4.5), 2: (8.9, 4.5), 3: (10.6, 4.5), 4: (5.7, 2.65),
             5: (7.8, 2.65), 6: (10.7, 2.65), 7: (9.6, 0.9), 8: (11.8, 0.9)}
CURVED = {(4, 0): -0.35, (8, 3): 0.3}   # edges drawn as arcs, so that they do not cross nodes

# The example tree (trees and BFS/DFS order)
TREE_EDGES = [(0, 1), (0, 2), (0, 3), (1, 4), (1, 5), (3, 6), (6, 7), (6, 8)]
TREE_POS = {0: (5.0, 6.0), 1: (2.8, 4.2), 2: (5.0, 4.2), 3: (7.2, 4.2), 4: (1.7, 2.4),
            5: (3.9, 2.4), 6: (7.2, 2.4), 7: (6.1, 0.6), 8: (8.3, 0.6)}


def new_figure(width, height, xlim, ylim):
    fig, ax = plt.subplots(figsize=(width, height))
    fig.patch.set_facecolor(BACKGROUND)
    ax.set_facecolor(BACKGROUND)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def save(fig, name, tight=True):
    if tight:
        fig.savefig(HERE / name, dpi=200, bbox_inches="tight", pad_inches=0.08, facecolor=BACKGROUND)
    else:   # fixed canvas: images of the same size, e.g. for a question and its answer
        fig.savefig(HERE / name, dpi=200, facecolor=BACKGROUND)
    plt.close(fig)
    print("saved", name)


def draw_node(ax, pos, label, edge=TEXT, color=TEXT, lw=1.5, face="#FFFFFF", r=R, size=17):
    c = Circle(pos, r, facecolor=face, edgecolor=edge, linewidth=lw, zorder=3)
    ax.add_patch(c)
    ax.text(pos[0], pos[1], str(label), ha="center", va="center", fontsize=size, color=color, zorder=4)
    return c


def draw_edge(ax, a, b, directed=True, color=TEXT, lw=1.4, rad=0.0, dashed=False, zorder=2):
    ax.add_patch(FancyArrowPatch(a.center, b.center, patchA=a, patchB=b, shrinkA=1, shrinkB=1,
                                 connectionstyle=f"arc3,rad={rad}",
                                 arrowstyle="-|>" if directed else "-", mutation_scale=15,
                                 color=color, linewidth=lw, linestyle=(0, (4, 3)) if dashed else "-",
                                 zorder=zorder))


def pointer(ax, text, xytext, xy, color=TEXT, ha="left", rad=0.2, size=15):
    """A label with a thin curved pointer line to xy."""
    ax.annotate(text, xy=xy, xytext=xytext, ha=ha, va="center", fontsize=size, color=color, zorder=5,
                arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1, mutation_scale=10,
                                connectionstyle=f"arc3,rad={rad}", shrinkA=4, shrinkB=2))


def draw_graph(ax, highlight=None, node_style=None, dashed=()):
    """The example graph. highlight: {(i, j): colour} for thick coloured edges.
    node_style: {i: colour} for coloured node borders and labels."""
    highlight = highlight or {}
    node_style = node_style or {}
    circles = {}
    for i, pos in GRAPH_POS.items():
        col = node_style.get(i)
        circles[i] = draw_node(ax, pos, i, edge=col or TEXT, color=col or TEXT, lw=2.6 if col else 1.5)
    for i, j in EDGES:
        col = highlight.get((i, j))
        draw_edge(ax, circles[i], circles[j], color=col or TEXT, lw=3 if col else 1.4,
                  rad=CURVED.get((i, j), 0.0), zorder=2.5 if col else 2, dashed=(i, j) in dashed)
    return circles


# ---------------------------------------------------------------- stacks and queues
MONO = {"family": "DejaVu Sans Mono", "fontsize": 14}


def stack():
    """A stack with Python values in its boxes (bottom to top); push and pop at the top."""
    fig, ax = new_figure(4.2, 3.6, (0, 4.2), (-0.3, 3.9))
    for k, value in enumerate(["42", "'cat'", "3.14", "True"]):
        top = k == 3
        ax.add_patch(Rectangle((1.0, 0.1 + 0.62 * k), 2.0, 0.5, facecolor=CLAY_TINT if top else "#FFFFFF",
                               edgecolor=CLAY if top else TEXT, linewidth=2 if top else 1.4))
        ax.text(2.0, 0.1 + 0.62 * k + 0.25, value, ha="center", va="center", color=TEXT, **MONO)
    ax.text(3.2, 0.1 + 0.62 * 3 + 0.25, "top", ha="left", va="center", fontsize=16, color=CLAY,
            fontweight="bold")
    ax.text(3.2, 0.35, "bottom", ha="left", va="center", fontsize=16, color=SECONDARY)
    for x, (y0, y1), label in [(1.5, (3.55, 2.75), "push"), (2.5, (2.75, 3.55), "pop")]:
        ax.add_patch(FancyArrowPatch((x, y0), (x, y1), arrowstyle="-|>", mutation_scale=18, color=CLAY,
                                     linewidth=2.2))
        ax.text(x, 3.75, label, ha="center", va="center", fontsize=16, color=TEXT)
    save(fig, "stack.png")


def queue():
    """A queue with Python values in its boxes (front to rear, as the people on the Queues slide)."""
    fig, ax = new_figure(8.4, 2.2, (-2.1, 10.5), (-0.6, 1.9))
    w = 1.5
    for k, value in enumerate(["'Ana'", "'Ben'", "'Cai'", "'Dev'", "'Eva'"]):
        front = k == 0
        ax.add_patch(Rectangle((0.5 + w * k, 0.2), w - 0.12, 0.9, facecolor=CLAY_TINT if front else "#FFFFFF",
                               edgecolor=CLAY if front else TEXT, linewidth=2 if front else 1.4))
        ax.text(0.5 + w * k + (w - 0.12) / 2, 0.65, value, ha="center", va="center", color=TEXT, **MONO)
    ax.text(0.5 + (w - 0.12) / 2, -0.2, "front", ha="center", va="center", fontsize=16, color=CLAY,
            fontweight="bold")
    ax.text(0.5 + 4 * w + (w - 0.12) / 2, -0.2, "rear", ha="center", va="center", fontsize=16, color=SECONDARY)
    ax.add_patch(FancyArrowPatch((0.25, 0.65), (-1.3, 0.65), arrowstyle="-|>", mutation_scale=18, color=CLAY,
                                 linewidth=2.2))
    ax.text(-0.55, 1.2, "dequeue", ha="center", va="center", fontsize=16, color=TEXT)
    ax.add_patch(FancyArrowPatch((9.7, 0.65), (8.1, 0.65), arrowstyle="-|>", mutation_scale=18, color=CLAY,
                                 linewidth=2.2))
    ax.text(8.9, 1.2, "enqueue", ha="center", va="center", fontsize=16, color=TEXT)
    save(fig, "queue.png")


def book_stack():
    """Analogy for a stack: a pile of books. push puts a book on top, pop takes the top book off."""
    fig, ax = new_figure(5.4, 3.6, (0.5, 7.2), (-0.3, 4.9))
    books = [(0.0, 4.4, GREEN), (0.35, 3.8, CLAY), (0.1, 4.1, GREY), (0.5, 3.6, GREEN), (0.25, 3.9, CLAY)]
    h, y = 0.55, 0.0
    for k, (x, w, col) in enumerate(books):
        top = k == len(books) - 1
        ax.add_patch(FancyBboxPatch((x + 1.0, y), w, h - 0.06, boxstyle="round,pad=0,rounding_size=0.08",
                                    facecolor=col, edgecolor="none", alpha=1.0 if top else 0.85))
        # a light band on the spine, like a book title
        ax.add_patch(Rectangle((x + 1.0 + w * 0.3, y + 0.17), w * 0.4, 0.16, facecolor="#FFFFFF", alpha=0.55,
                               edgecolor="none"))
        y += h
    # push and pop both happen at the top
    ax.add_patch(FancyArrowPatch((2.2, 4.3), (2.2, 2.95), arrowstyle="-|>", mutation_scale=18, color=CLAY,
                                 linewidth=2.2))
    ax.text(2.2, 4.6, "push", ha="center", va="center", fontsize=16, color=TEXT)
    ax.add_patch(FancyArrowPatch((3.8, 2.95), (3.8, 4.3), arrowstyle="-|>", mutation_scale=18, color=CLAY,
                                 linewidth=2.2))
    ax.text(3.8, 4.6, "pop", ha="center", va="center", fontsize=16, color=TEXT)
    ax.text(5.5, 2.45, "top", ha="left", va="center", fontsize=16, color=CLAY, fontweight="bold")
    ax.text(5.5, 0.25, "bottom", ha="left", va="center", fontsize=16, color=SECONDARY)
    save(fig, "book_stack.png")


def person(ax, x, color, face="#FFFFFF"):
    """A simple person icon standing on the ground line y = 0."""
    ax.add_patch(FancyBboxPatch((x - 0.38, 0.0), 0.76, 1.25, boxstyle="round,pad=0,rounding_size=0.3",
                                facecolor=face, edgecolor=color, linewidth=1.8))
    ax.add_patch(Circle((x, 1.62), 0.3, facecolor=face, edgecolor=color, linewidth=1.8))


def people_queue():
    """Analogy for a queue: people waiting at a counter. enqueue: join at the rear; dequeue: leave at the
    front."""
    fig, ax = new_figure(8.4, 3.2, (-2.6, 9.6), (-0.9, 3.2))
    ax.add_patch(Rectangle((-2.2, 0.0), 0.5, 1.5, facecolor=GREY_TINT, edgecolor=SECONDARY, linewidth=1.4))
    ax.text(-1.95, -0.45, "counter", ha="center", va="center", fontsize=13, color=SECONDARY)
    for k, x in enumerate([0.4, 1.6, 2.8, 4.0, 5.2]):
        front = k == 0
        person(ax, x, CLAY if front else TEXT, face=CLAY_TINT if front else "#FFFFFF")
    ax.plot([-2.4, 9.4], [0, 0], color=GREY, lw=1)
    ax.text(0.4, -0.45, "front", ha="center", va="center", fontsize=15, color=CLAY, fontweight="bold")
    ax.text(5.2, -0.45, "rear", ha="center", va="center", fontsize=15, color=SECONDARY)
    # the newcomer joins at the rear
    person(ax, 7.6, CLAY)
    ax.add_patch(FancyArrowPatch((7.0, 2.35), (5.9, 2.35), arrowstyle="-|>", mutation_scale=18, color=CLAY,
                                 linewidth=2.2))
    ax.text(6.45, 2.75, "enqueue", ha="center", va="center", fontsize=16, color=TEXT)
    # the first person leaves at the front
    ax.add_patch(FancyArrowPatch((0.1, 2.35), (-1.0, 2.35), arrowstyle="-|>", mutation_scale=18, color=CLAY,
                                 linewidth=2.2))
    ax.text(-0.45, 2.75, "dequeue", ha="center", va="center", fontsize=16, color=TEXT)
    save(fig, "people_queue.png")


# ---------------------------------------------------------------- trees
def tree_terms(step):
    """Tree terminology, built up in steps (tree_terms_1-6.png, stacked on the slide; fixed canvas):
    1 root, node, edge; 2 parent, children, siblings; 3 leaves; 4 path; 5 subtree; 6 levels and height.
    Relations are written out ("1: parent of 4 and 5") rather than pointed at, so they are unambiguous."""
    fig, ax = new_figure(9.6, 5.3, (-1.0, 12.4), (-0.6, 6.8))   # top at 6.8: room for the root node (6.0 + R)
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)   # fixed canvas without margins
    if step >= 5:   # subtree rooted at 3: shaded area behind the nodes
        ax.add_patch(FancyBboxPatch((5.55, 0.05), 3.35, 4.75, boxstyle="round,pad=0,rounding_size=0.3",
                                    facecolor=GREEN_TINT, edgecolor="none", zorder=1))
        ax.text(7.2, -0.3, "subtree (rooted at 3)", ha="center", va="center", fontsize=15, color=GREEN,
                fontweight="bold")
    family = {1, 4, 5} if step >= 2 else set()
    leaves = {2, 4, 5, 7, 8} if step >= 3 else set()
    circles = {i: draw_node(ax, p, i, edge=GREEN if i in family else TEXT, lw=2.6 if i in family else 1.5,
                            face=CLAY_TINT if i in leaves else "#FFFFFF")
               for i, p in TREE_POS.items()}
    path = {(0, 3), (3, 6), (6, 8)} if step >= 4 else set()
    for i, j in TREE_EDGES:
        col = CLAY if (i, j) in path else (GREEN if i in family and j in family else TEXT)
        draw_edge(ax, circles[i], circles[j], directed=False, color=col, lw=1.4 if col == TEXT else 3)
    # 1: root, node, edge
    pointer(ax, "root", (2.6, 6.3), (4.55, 6.05), ha="right", rad=-0.1)
    pointer(ax, "edge", (6.9, 6.3), (6.2, 5.1), rad=0.2)
    pointer(ax, "node", (5.0, 2.85), (5.0, 3.72), ha="center", rad=0.0)
    # 2: parent, children, siblings
    if step >= 2:
        ax.text(2.2, 4.2, "1: parent of 4 and 5", ha="right", va="center", fontsize=15, color=GREEN,
                fontweight="bold")
        ax.text(2.8, 1.65, "4 and 5: children of 1", ha="center", va="center", fontsize=15, color=GREEN,
                fontweight="bold")
        ax.text(2.8, 1.2, "4 and 5: siblings", ha="center", va="center", fontsize=15, color=GREEN,
                fontweight="bold")
    # 3: leaves (key at the bottom left)
    if step >= 3:
        ax.add_patch(Circle((-0.55, 0.25), 0.2, facecolor=CLAY_TINT, edgecolor=TEXT, linewidth=1.2))
        ax.text(-0.2, 0.25, "leaf: a node without children", ha="left", va="center", fontsize=15, color=TEXT)
    # 4: path
    if step >= 4:
        ax.text(8.0, 3.3, "path from 0 to 8", ha="left", va="center", fontsize=15, color=CLAY, fontweight="bold")
    # 6: levels and height on the right
    if step >= 6:
        for lvl, y in enumerate([6.0, 4.2, 2.4, 0.6]):
            ax.plot([9.6, 10.3], [y, y], color=GREY_TINT, lw=1, zorder=0)
            ax.text(10.4, y, f"level {lvl}", ha="left", va="center", fontsize=14, color=SECONDARY)
        ax.plot([11.75, 11.9, 11.9, 11.75], [6.0, 6.0, 0.6, 0.6], color=SECONDARY, lw=1)
        ax.text(12.0, 3.3, "height = 3", ha="left", va="center", fontsize=14, color=SECONDARY, rotation=90)
    save(fig, f"tree_terms_{step}.png", tight=False)


def tree_order(order, name, title):
    """The example tree with letters as node labels and the visit order (1, 2, ...) in a clay circle
    to the left of each node."""
    fig, ax = new_figure(5.4, 4.6, (0.4, 9.2), (-0.3, 7.2))
    letters = "ABCDEFGHI"
    circles = {i: draw_node(ax, p, letters[i]) for i, p in TREE_POS.items()}
    for i, j in TREE_EDGES:
        draw_edge(ax, circles[i], circles[j], directed=True)
    for k, i in enumerate(order):
        x, y = TREE_POS[i]
        ax.text(x - 0.72, y + 0.1, str(k + 1), ha="center", va="center", fontsize=12, color="#FFFFFF",
                fontweight="bold", zorder=6,
                bbox=dict(boxstyle="circle,pad=0.25", facecolor=CLAY, edgecolor="none"))
    ax.text(5.0, 7.0, title, ha="center", va="center", fontsize=16, color=TEXT, fontweight="bold")
    save(fig, name)


# ---------------------------------------------------------------- graphs
def graph_terms(step):
    """Graph terminology, built up in steps (graph_terms_1-4.png, stacked on the slide; fixed canvas):
    1 node, edge; 2 parent and child of the edge 8 -> 3; 3 a path; 4 a cycle.
    Relations are written out ("8: parent (source) of 3"), so they are unambiguous."""
    fig, ax = new_figure(9.6, 5.2, (3.2, 16.4), (-0.15, 7.0))
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)   # fixed canvas without margins
    hl, nodes, dashed = {}, {}, set()
    if step >= 2:   # parent and child (green, as on the tree slide)
        hl[(8, 3)] = GREEN
        nodes = {8: GREEN, 3: GREEN}
    if step >= 3:
        hl.update({(0, 3): CLAY, (3, 6): CLAY, (6, 8): CLAY})
    if step >= 4:
        dashed = {(2, 6), (6, 7), (7, 5), (5, 2)}   # dashed: unlike the solid parent/child edge
        hl.update({e: GREEN for e in dashed})
    draw_graph(ax, highlight=hl, node_style=nodes, dashed=dashed)
    pointer(ax, "node", (10.3, 6.7), (8.85, 6.55), rad=0.15)
    pointer(ax, "edge", (6.6, 6.6), (7.55, 5.5), ha="right", rad=-0.25)
    if step >= 2:
        ax.text(11.2, 4.85, "3: child (destination) of 8", ha="left", va="center", fontsize=15, color=GREEN,
                fontweight="bold")
        ax.text(12.35, 0.9, "8: parent (source) of 3", ha="left", va="center", fontsize=15, color=GREEN,
                fontweight="bold")
    if step >= 3:
        ax.text(9.9, 5.85, "path from 0 to 8", ha="left", va="center", fontsize=15, color=CLAY,
                fontweight="bold")
    if step >= 4:
        ax.annotate("cycle: 2, 6, 7, 5, back to 2", xy=(8.65, 1.8), xytext=(7.3, 0.45), ha="right", va="center",
                    fontsize=15, color=GREEN, fontweight="bold", zorder=5,
                    arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1, mutation_scale=10,
                                    connectionstyle="arc3,rad=0.25", shrinkA=4, shrinkB=2))
    save(fig, f"graph_terms_{step}.png", tight=False)


def graph():
    fig, ax = new_figure(6.0, 5.0, (4.4, 13.2), (0.0, 7.0))
    draw_graph(ax)
    save(fig, "graph.png")


def shortest_path(show_path):
    fig, ax = new_figure(6.4, 5.2, (4.6, 13.2), (0.2, 7.2))
    hl = {(3, 6): CLAY, (6, 5): CLAY, (5, 1): CLAY} if show_path else {}
    draw_graph(ax, highlight=hl, node_style={3: CLAY, 1: CLAY})
    ax.text(10.85, 5.25, "start", ha="center", va="center", fontsize=15, color=CLAY, fontweight="bold")
    ax.text(7.75, 4.2, "end", ha="center", va="center", fontsize=15, color=CLAY, fontweight="bold")
    save(fig, f"shortest_path_{int(show_path)}.png", tight=False)


# ---------------------------------------------------------------- social networks (made-up example)
FRIENDS_POS = {"Ana": (0.0, 1.6), "Ben": (0.0, 0.0), "Cai": (1.4, 0.8),
               "Dev": (2.9, 0.8), "Eva": (4.3, 1.6), "Fin": (4.3, 0.0)}
FRIENDS = [("Ana", "Ben"), ("Ana", "Cai"), ("Ben", "Cai"), ("Cai", "Dev"), ("Dev", "Eva"), ("Dev", "Fin"),
           ("Eva", "Fin")]
FOLLOW_DX = 6.6   # the second panel is shifted to the right
FOLLOW_POS = {"Eva": (2.15, 0.8), "Ana": (0.75, 2.0), "Ben": (0.1, 0.5), "Cai": (1.2, -0.75),
              "Dev": (3.4, -0.6), "Fin": (4.2, 1.2)}
FOLLOWS = [("Ana", "Eva"), ("Ben", "Eva"), ("Cai", "Eva"), ("Dev", "Eva"), ("Fin", "Eva"), ("Eva", "Dev"),
           ("Ben", "Ana")]


def social_networks(step):
    """Made-up example: the same six people as friends (undirected) and as followers on social media
    (directed). social_1.png: friendship only; social_2.png: both panels; social_3.png: the brokers (Cai, Dev)
    and the most followed person (Eva) marked. Stacked on the slide."""
    fig, ax = new_figure(9.6, 3.9, (-0.8, 11.6), (-1.45, 3.6))
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)   # fixed canvas without margins
    r, size = 0.5, 14
    ax.text(2.15, 3.15, "Friendship (undirected)", ha="center", va="center", fontsize=16, color=TEXT,
            fontweight="bold")
    brokers = {"Cai", "Dev"} if step >= 3 else set()
    circles = {n: draw_node(ax, p, n, r=r, size=size, edge=GREEN if n in brokers else TEXT,
                            color=GREEN if n in brokers else TEXT, lw=2.6 if n in brokers else 1.5)
               for n, p in FRIENDS_POS.items()}
    for a, b in FRIENDS:
        bridge = a in brokers and b in brokers
        draw_edge(ax, circles[a], circles[b], directed=False, color=GREEN if bridge else TEXT,
                  lw=3 if bridge else 1.4)
    if step >= 2:
        ax.text(2.15 + FOLLOW_DX, 3.15, "Who follows whom (directed)", ha="center", va="center", fontsize=16,
                color=TEXT, fontweight="bold")
        hub = {"Eva"} if step >= 3 else set()
        circles = {n: draw_node(ax, (x + FOLLOW_DX, y), n, r=r, size=size, edge=CLAY if n in hub else TEXT,
                                color=CLAY if n in hub else TEXT, lw=2.6 if n in hub else 1.5,
                                face=CLAY_TINT if n in hub else "#FFFFFF")
                   for n, (x, y) in FOLLOW_POS.items()}
        for a, b in FOLLOWS:
            mutual = (b, a) in FOLLOWS
            draw_edge(ax, circles[a], circles[b], rad=0.25 if mutual else 0.0)
    save(fig, f"social_{step}.png", tight=False)


if __name__ == "__main__":
    stack()
    queue()
    book_stack()
    people_queue()
    for step in range(1, 7):
        tree_terms(step)
    tree_order([0, 1, 2, 3, 4, 5, 6, 7, 8], "bfs_order.png", "Breadth first")
    tree_order([0, 1, 4, 5, 2, 3, 6, 7, 8], "dfs_order.png", "Depth first")
    for step in range(1, 5):
        graph_terms(step)
    graph()
    shortest_path(False)
    shortest_path(True)
    for step in range(1, 4):
        social_networks(step)
