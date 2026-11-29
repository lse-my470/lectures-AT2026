"""Draws the sorting videos of the week 10 lecture:
  sorting_bubble.mp4, sorting_selection.mp4, sorting_insertion.mp4, sorting_merge.mp4
      one algorithm on a random list of 12 items, slowly (slides "... Sort in Action"), without counts,
      so that they do not give away the answer to the poll before the race
  sorting_race.mp4
      all four on the same random list of 20 items, side by side (slide "Sorting Algorithms Side by Side"),
      with the number of comparisons but without Big-O labels (the time complexity comes later)

The first frame shows the unsorted list; after that, one frame is one comparison, so the race shows how
many comparisons each algorithm needs.
The algorithms follow the code on the slides (selection sort moves the largest item to the end).
Visual idea (bars; red for the items being compared, green once sorted) after the sorting visualiser
in AlgorithmVisualizer by Mohammad Tamimul Ehsan (MIT License,
https://github.com/TamimEhsan/AlgorithmVisualizer); no code from that project is used.
Run with:  python make_sorting_animation.py   (needs matplotlib and ffmpeg)
A video (not a GIF) so that it starts only when you press play on the slide and does not loop.
"""
import random
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.animation import FFMpegWriter, FuncAnimation

GREEN, GREEN_LIGHT, CLAY = "#4f6e51", "#a8cdae", "#b0603a"
TEXT, SECONDARY, GREY, BACKGROUND = "#212121", "#5f5f5f", "#bdbdbd", "#fafafa"
plt.rcParams.update({"font.family": "sans-serif",
                     "font.sans-serif": ["Helvetica Neue", "Arial", "DejaVu Sans"],
                     "font.size": 13})
HERE = Path(__file__).parent
N, SEED = 20, 470                # the race
N_SINGLE, SEED_SINGLE = 12, 10   # the videos of the single algorithms
HOLD = 1             # the video stops on its last frame, so no long hold is needed


# Each generator yields one state per comparison: (list, compared positions, final positions, sorted part)
def bubble(L):
    L = L[:]
    final = set()
    for passnum in range(len(L) - 1, 0, -1):
        for i in range(passnum):
            if L[i] > L[i + 1]:
                L[i], L[i + 1] = L[i + 1], L[i]
            yield L[:], {i, i + 1}, set(final), set()
        final.add(passnum)
    final.add(0)
    yield L[:], set(), final, set()


def selection(L):
    L = L[:]
    final = set()
    for pos in range(len(L) - 1, 0, -1):
        max_pos = 0
        for i in range(1, pos + 1):
            yield L[:], {i, max_pos}, set(final), set()
            if L[i] > L[max_pos]:
                max_pos = i
        L[pos], L[max_pos] = L[max_pos], L[pos]
        final.add(pos)
    final.add(0)
    yield L[:], set(), final, set()


def insertion(L):
    L = L[:]
    for i in range(1, len(L)):
        pos = i
        while pos > 0:
            # shown as a swap of neighbours, so that the current item stays visible while it moves left
            yield L[:], {pos - 1, pos}, set(), set(range(i))
            if L[pos - 1] > L[pos]:
                L[pos - 1], L[pos] = L[pos], L[pos - 1]
                pos -= 1
            else:
                break
    yield L[:], set(), set(range(len(L))), set()


def merge_sort(L):
    A = L[:]
    merged = set()

    def sort(lo, hi):                       # sorts A[lo:hi], like merge_sort(L) on the slide
        if hi - lo <= 1:
            return
        mid = lo + (hi - lo) // 2
        yield from sort(lo, mid)
        yield from sort(mid, hi)
        left, right = A[lo:mid], A[mid:hi]
        i, j, k = 0, 0, lo
        while i < len(left) and j < len(right):
            # the result so far sits in A[lo:k], the remaining items of left and right follow it
            A[k:hi] = left[i:] + right[j:]
            yield A[:], {k, k + len(left) - i}, set(), merged | set(range(lo, k))
            if left[i] < right[j]:
                A[k] = left[i]
                i += 1
            else:
                A[k] = right[j]
                j += 1
            k += 1
        A[k:hi] = left[i:] + right[j:]      # one list is empty: add the rest
        merged.update(range(lo, hi))

    yield from sort(0, len(A))
    yield A[:], set(), set(range(len(A))), set()


def colour_bars(bars, values, compared, final, part):
    for idx, (bar, v) in enumerate(zip(bars, values)):
        bar.set_height(v)
        if idx in compared:
            bar.set_color(CLAY)
        elif idx in final:
            bar.set_color(GREEN)
        elif idx in part:
            bar.set_color(GREEN_LIGHT)
        else:
            bar.set_color(GREY)


def save(anim, fig, name, fps):
    writer = FFMpegWriter(fps=fps, codec="libx264", extra_args=["-pix_fmt", "yuv420p", "-movflags", "+faststart"])
    anim.save(HERE / name, writer=writer, dpi=100, savefig_kwargs={"facecolor": BACKGROUND})
    plt.close(fig)


def single(gen, name):
    """One algorithm, slowly: no title (the slide has it), no counts."""
    random.seed(SEED_SINGLE)
    data = random.sample(range(5, 100), N_SINGLE)
    run = [(data[:], set(), set(), set())] + list(gen(data))
    fig, ax = plt.subplots(figsize=(10, 3.4))
    fig.patch.set_facecolor(BACKGROUND)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.97, bottom=0.03)
    ax.set_facecolor(BACKGROUND)
    ax.set_xlim(-0.7, N_SINGLE - 0.3)
    ax.set_ylim(0, 102)
    ax.axis("off")
    bars = ax.bar(range(N_SINGLE), data, width=0.7, color=GREY)

    def draw(t):
        colour_bars(bars, *run[min(t, len(run) - 1)])
        return []

    save(FuncAnimation(fig, draw, frames=len(run) + HOLD, blit=False), fig, name, fps=3)
    print("saved", name, f"({len(run) - 2} comparisons, {(len(run) + HOLD) / 3:.0f} s)")


def race():
    random.seed(SEED)
    data = random.sample(range(5, 100), N)
    algorithms = [("Bubble sort", bubble), ("Selection sort", selection),
                  ("Insertion sort", insertion), ("Merge sort", merge_sort)]
    # frame 0: the unsorted list before any comparison; the last state is the "done" state
    runs = [[(data[:], set(), set(), set())] + list(f(data)) for _, f in algorithms]
    counts = [len(r) - 2 for r in runs]     # minus the start frame and the "done" state
    frames = max(len(r) for r in runs) + HOLD

    fig, axes = plt.subplots(2, 2, figsize=(10, 5.4))
    fig.patch.set_facecolor(BACKGROUND)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.9, bottom=0.04, hspace=0.45, wspace=0.08)
    panels = []
    for ax, (name, _) in zip(axes.flat, algorithms):
        ax.set_facecolor(BACKGROUND)
        ax.set_xlim(-0.7, N - 0.3)
        ax.set_ylim(0, 105)
        ax.axis("off")
        bars = ax.bar(range(N), data, width=0.75, color=GREY)
        ax.text(-0.5, 118, name, ha="left", va="bottom", fontsize=15, fontweight="bold", color=TEXT)
        counter = ax.text(-0.5, 108, "", ha="left", va="bottom", fontsize=12, color=SECONDARY)
        panels.append((bars, counter))

    def draw(t):
        for (bars, counter), run, count in zip(panels, runs, counts):
            step = min(t, len(run) - 1)
            colour_bars(bars, *run[step])
            if t >= len(run) - 1:
                counter.set_text(f"sorted after {count} comparisons")
                counter.set_color(GREEN)
                counter.set_fontweight("bold")
            else:
                counter.set_text(f"comparisons: {step}")
                counter.set_color(SECONDARY)
                counter.set_fontweight("normal")
        return []

    save(FuncAnimation(fig, draw, frames=frames, blit=False), fig, "sorting_race.mp4", fps=12)
    print("saved sorting_race.mp4:", dict(zip([a[0] for a in algorithms], counts)), "comparisons,", frames, "frames")


def main():
    for gen, name in [(bubble, "sorting_bubble.mp4"), (selection, "sorting_selection.mp4"),
                      (insertion, "sorting_insertion.mp4"), (merge_sort, "sorting_merge.mp4")]:
        single(gen, name)
    race()


if __name__ == "__main__":
    main()
