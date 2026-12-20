# Lesson 9. How does one qubit fit into nine wires?

In [Lesson 8](08_bell_parity.md), two check results singled out one Bell state. A code that carries a message needs two *orthogonal* states for logical zero and logical one. This means a suitable measurement can tell them apart with certainty. Yet the error checks must give the same clean readings for both states and preserve every superposition of them. How can we build such a pair with the repetition circuits we already know?

## Three blocks of three

Our message starts on wire 1 in the state $\alpha|0\rangle+\beta|1\rangle$, with $|\alpha|^2+|\beta|^2=1$. The other eight wires begin in zero. The gates and channel are ideal. At the end we'll undo the encoding and measure wire 1 to see what survived.

The nine wires form three blocks. In each block the first wire, called the **leader** here, will control two CNOTs. An arrow points from the control to its target.

| | Block 1 | Block 2 | Block 3 |
| --- | --- | --- | --- |
| Wires | 1, 2, 3 | 4, 5, 6 | 7, 8, 9 |
| CNOTs within the block | 1 → 2 and 1 → 3 | 4 → 5 and 4 → 6 | 7 → 8 and 7 → 9 |

Before using those six gates, we connect the three leaders. CNOTs from 1 to 4 and from 1 to 7 give $\alpha|000\rangle+\beta|111\rangle$ on the leaders. A Hadamard on each leader changes this to $\alpha|+++\rangle+\beta|---\rangle$. This is the **outer encoding**, the three-wire phase-flip code from [Lesson 7](07_phase_flip_correction.md). The other six wires are still zero.

Now what do the CNOTs **within** a block do? If the leader is plus, the starting state of its block is $(|000\rangle+|100\rangle)/\sqrt{2}$. The gates leave 000 alone and take 100 to 111. A minus leader sends the same two words through the same gates, carrying its minus sign with it. We call the resulting block states

$$
G_+=\frac{|000\rangle+|111\rangle}{\sqrt{2}},
\qquad G_-=\frac{|000\rangle-|111\rangle}{\sqrt{2}}.
$$

Encoding each leader with the three-wire bit-flip code is the **inner encoding**. Putting one code inside another this way is called *concatenation*. [Spencer et al., §3.3, Fig. 4 and Eqs. (3.24) to (3.25), pp. 22 to 23](https://arxiv.org/pdf/2605.29137v1#page=22)

## Where are the two message amplitudes?

| Original input | Block 1 | Block 2 | Block 3 |
| --- | --- | --- | --- |
| Zero | $G_+$ | $G_+$ | $G_+$ |
| One | $G_-$ | $G_-$ | $G_-$ |

For a superposition the encoder acts on each row and keeps its amplitude. Writing the block states side by side denotes their joint state in wire order. The encoded qubit is

$$
|\psi_L\rangle=\alpha\,G_+G_+G_+ + \beta\,G_-G_-G_- .
$$

Each amplitude belongs to a whole nine-wire term. Imagine that a plus input had instead made three independent copies of $(G_++G_-)/\sqrt{2}$. Their product would contain mixed terms such as $G_+G_+G_-$. Our circuit gives only the two combinations in the table. [Roffe, §4.6, Eqs. (41) to (43), p. 15](https://arxiv.org/pdf/1907.11157v1#page=15)

What amplitude should the word 000 000 000 have? For either the zero or one input it is $1/\sqrt{8}$, and there are eight nonzero words in the 0/1 basis. For a plus input the two contributions add to $(1/\sqrt{8}+1/\sqrt{8})/\sqrt{2}=1/2$. For minus they cancel. **Reveal encoded amplitudes** shows the calculation for the selected input. [Run the experiment](https://shahpoll.github.io/QEC/experiments/09_shor_encoding.html) · [Notebook source](../notebooks/09_shor_encoding.py)

## Back to one wire

Running the gates in reverse order undoes the encoder. The inner CNOTs undo themselves, the Hadamards undo the three changes of basis, and the outer CNOTs return the extra leaders to zero. All eight extra wires now read zero. How could we check that wire 1 kept the relative sign of the original message?

| Decoded input | Direct 0/1 readout (Z) | $H$ then 0/1 readout (X) |
| --- | --- | --- |
| Plus | 0 or 1, each with probability $1/2$ | 0 with certainty |
| Minus | 0 or 1, each with probability $1/2$ | 1 with certainty |

The final Hadamard turns a relative sign into a definite detector reading. **Reveal decoded readout** lets us compare the two bases on fresh preparations. These code lines calculate the X-basis probabilities for input amplitudes called `alpha` and `beta`.

~~~python
encoded = shor_code.encode(alpha, beta)
p0, p1 = shor_code.decoded_readout(encoded, "X")
~~~

Python assigns the two returned probabilities to `p0` and `p1` in that order. [Shared circuit code](../notebooks/shor_code.py)

**For discussion.** If we paused after the three Hadamards, which wires would carry the message? After encoding a minus input, where would its minus sign appear in the block expression? Which detector reading, after decoding, could verify that sign?

[Lesson index](../README.md#reading-together) · [Next · 10. How precisely must we locate an error to repair it?](10_shor_recovery.md)
