# Investigation 5. Can every check pass after a failed repair?

Prepare an arbitrary encoded state of two logical qubits on a small **toric code**. With no disturbance, every check gives $+1$. Now apply a phase flip $Z$ to each edge along a chosen path. Measure the checks at the vertices, use their readings to choose a repair, then measure them again. All operations and readings are ideal.

In [Lesson 10](../../lessons/10_shor_recovery.md), a phase flip on wire 4 or on wire 5 called for the same repair. Here we can draw three possible paths between the same endpoints. **Will the same repair work for all three?**

[Run the experiment](https://shahpoll.github.io/QEC/experiments/lab_05_lattice.html) · [Notebook](../../notebooks/lab_05_lattice.py) · [Calculation](../../notebooks/lattice.py) · [Results](results.csv)

## What do we measure?

Draw nine vertices with coordinates $(x,y)$ from 0 to 2. Wrap each row and column back to its start. This joins opposite sides of the grid to make a torus. Place one qubit on each of its 18 edges. The label `h10` means a horizontal edge starting at $(1,0)$ and increasing $x$ by one. A vertical edge `v10` starts there and increases $y$ by one. Both coordinates wrap from 2 to 0.

~~~text
(0,0)──h00──(1,0)──h10──(2,0)──h20──(0,0)
  │           │
 v00         v10
  │           │
(0,1)──h01──(1,1)
~~~

The repeated $(0,0)$ is the same vertex. The sketch shows one full row and one square. A **star check** measures the product of $X$ on the four edges meeting at one vertex. A **plaquette check** measures the product of $Z$ around one square. Each is one joint measurement. These checks commute because a star and a square share zero or two edges. Every encoded state has eigenvalue $+1$ for each check. [Kitaev, §1, Eqs. (1) to (2) and Figs. 1 to 2](https://arxiv.org/pdf/quant-ph/9707021v1#page=2)

On the same qubit $XZ=-ZX$, so a $Z$ error reverses the star signs at both ends of its edge. Two reversals at an interior vertex cancel. The **syndrome** lists the vertices with sign $-1$. The plaquettes stay positive throughout this experiment.

## Three paths, one reading

Follow each path from $(0,0)$ to $(1,0)$ by hand. Which vertices have an odd number of affected edges? Our receiver picks the fewest edges with those same negative stars and applies $Z$ to each. We call the edges left after cancellation the **residual**. Remember that $Z^2=I$.

| Edges carrying errors | Negative stars | Repair | Residual |
| --- | --- | --- | --- |
| `h00` | $(0,0)$ and $(1,0)$ | `h00` | Empty |
| `v00 h01 v10` | Same | `h00` | One square |
| `h20 h10` | Same | `h00` | One full row |

The last path traverses two horizontal edges backwards. Direction makes no difference to $Z$. All three repairs leave every star positive. A square is a **contractible loop**. Its operator is a plaquette check, so it preserves every encoded state. The full row wraps around the torus once. Its operator acts as logical $Z$ on the first encoded qubit in our convention. It changes a logical plus to minus, although a logical zero would hide the error. [Dennis, Kitaev, Landahl and Preskill, §III.A, Figs. 2 to 4](https://arxiv.org/pdf/quant-ph/0110143v1#page=5)

To classify a closed residual, count horizontal edges crossing from $x=2$ to $0$, then vertical edges crossing from $y=2$ to $0$. Keep each count modulo two. These **winding parities** give $(1,0)$ for a full row and $(0,1)$ for a full column. A square crosses each seam zero or twice, so adding squares leaves both parities unchanged. Only $(0,0)$ preserves every encoded state. The simulation uses the original error to score the result **after** the receiver has chosen a repair.

![Three paths have the same negative stars. After one common repair they leave nothing, a plaquette or a loop winding around the torus.](figure.svg)

*The marked vertices in the top row have negative star readings. Opposite edge stubs meet across each periodic boundary. The receiver applies the same correction on `h00` in all three cases. Below, each pair gives the horizontal and vertical winding parities. Only (c) leaves a logical operation.*

## Which pairs should fail?

A single edge is the unique shortest route between its ends. Two edges of a three-edge row trick the receiver into completing that row. The same holds for columns. Three rows and three columns each give three such pairs, predicting $6\times3=18$ failures.

Could an equally short repair also cause trouble? Two distinct two-edge patterns with the same syndrome combine to form a four-edge loop. They cannot share one edge because the other two would have to join the same vertices. Four steps cannot wind around this torus. A single wrap in $x$ requires an odd number of horizontal steps and an even number of vertical ones. The same argument works in $y$. Wrapping in both directions takes at least six steps. The four edges therefore bound one square.

Each of nine squares splits into two complementary edge pairs in three ways. For each split the receiver chooses one pair, leaving a square for the other. We predict $9\times3=27$ such residuals. To settle ties reproducibly, try horizontal edges first, then vertical, visiting rows in increasing $y$ and increasing $x$ within each row. Take the first combination of minimum size.

## What did the calculation find?

| Applied $Z$ errors | Patterns | Empty residual | Square | Logical error |
| --- | ---: | ---: | ---: | ---: |
| None | 1 | 1 | 0 | 0 |
| One | 18 | 18 | 0 | 0 |
| Two | 153 | 108 | 27 | 18 |

The enumeration agreed with the prediction. Of $18\times17/2=153$ unordered pairs, 135 preserved the encoded state. These are exact pattern counts. They give no hardware failure rate or threshold. We considered one lattice size, one round of ideal recovery and only $Z$ errors.

As a separate check, the program combines square boundaries in every possible way, cancelling repeated edges. This is addition modulo two, also called addition over $\mathrm{GF}(2)$. It gives 256 distinct products. Across all 1,024 closed edge patterns, membership in this set agreed with zero winding parity. The tests also checked the repair length for every one of the 256 possible star syndromes by counting the fewest steps needed to toggle pairs of adjacent vertices.

## Repeat the calculation

Run these commands from the project folder to reproduce the table and the checks.

~~~sh
.venv/bin/python notebooks/lattice.py
.venv/bin/python -m unittest discover -s tests -p test_lattice.py
~~~

Add `--csv` to the first command to print [all 172 patterns](results.csv). The [tests](../../tests/test_lattice.py) compare this output with the saved table.

**For discussion.** Draw a closed row and a closed square. If the receiver reports no negative stars in either case, which known logical input and final measurement could tell the two cases apart? What information would you lose by testing only logical zero?

[Investigation index](../../README.md#investigations)
