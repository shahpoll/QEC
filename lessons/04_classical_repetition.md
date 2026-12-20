# Lesson 4. Can three bits protect one message?

Here our entire message is one **classical bit**, either 0 or 1. On a perfect channel, the receiver reads exactly what the sender wrote. Once a flip is possible, a received 1 could be an intact 1 or a 0 that changed on the way. How much extra information would let the receiver recover the message after one flip?

## How many flips change the vote?

The sender and receiver agree on two allowed strings, called **codewords**. A message of 0 is sent as **000**, and a message of 1 as **111**. This is the **three-bit repetition code**. We can copy a classical value into three positions. In [Lesson 3](03_two_wires.md), applying CNOT to a qubit in superposition produced an entangled state. Here each position holds an ordinary bit. [Roffe, §2, Eq. (1), p. 2](https://arxiv.org/pdf/1907.11157v1#page=2)

Number the positions **1, 2, 3 from left to right**. The receiver counts the ones. Two or three ones give a decoded message of 1. Zero or one gives a decoded message of 0. This rule is called **majority vote**.

Suppose we send 0. Flipping only the middle position gives 010, so the two zeros win the vote. If the left position also flips, which value wins now? The table assumes perfect readout and voting.

| Positions flipped during transmission | Received string | Ones | Decoded message |
| --- | --- | ---: | --- |
| None | 000 | 0 | 0 |
| 2 | 010 | 1 | 0 |
| 1 and 2 | 110 | 2 | 1 |
| 1, 2, and 3 | 111 | 3 | 1 |

One flip leaves two copies carrying the sent value, wherever it occurs. Two flips make the wrong value win. The disagreement in 110 still tells the receiver that something happened. With three flips, 111 is an allowed codeword, so even that warning disappears. Exchanging 0 and 1 throughout the table gives the same argument for a message of 1. [Roffe, §2, pp. 2 to 3](https://arxiv.org/pdf/1907.11157v1#page=2)

The [repetition notebook](https://shahpoll.github.io/QEC/experiments/04_classical_repetition.html) shows an uncoded **Message bit** arriving safely on a perfect channel. For its three-bit transmission, **Flip position 1**, **Flip position 2**, and **Flip position 3** select exactly which bits change. **Show the vote** gives the receiver's count and decoded message.

## Could 010 have started as 111?

Suppose all we have is the received string **010**. Its two zeros win the vote, but we can trace it back to either allowed codeword. Which positions must have flipped in each case?

| Sent message | Transmitted | What must have happened to receive 010? |
| --- | --- | --- |
| 0 | 000 | Only the middle bit flipped. |
| 1 | 111 | Both outer bits flipped. The middle bit stayed 1. |

The receiver sees the same three bits in both histories, so the vote gives 0 for both. It recovers the sent message in the first history and guesses wrong in the second. **Show both histories** in the notebook puts the paths side by side.

**Why favor the first history?** Suppose 0 and 1 are equally likely messages. Each transmitted position flips independently with the same probability $p$ in either direction, where $0<p<1/2$. A position stays unchanged with probability $1-p$. Multiply the three position probabilities to calculate the chance of receiving this exact string for each possible message.

- Given 000, the required pattern is *stay, flip, stay*. Its probability is $(1-p)p(1-p)=p(1-p)^2$.
- Given 111, the required pattern is *flip, stay, flip*. Its probability is $p(1-p)p=p^2(1-p)$.

The first probability divided by the second is $(1-p)/p$, which is greater than 1 whenever $p<1/2$ in our model. For example, at $p=0.1$ the two probabilities are $0.081$ and $0.009$. With equal initial chances for the messages, the first history is nine times as likely as the second after seeing 010. The vote chooses the more likely history, and the other history is still possible. Each calculation counts one exact flip pattern because receiving 010 fixes the positions.

## How does Python count the vote?

~~~python
message = 0
received = [message, message, message]
received[1] = 1 - received[1]
ones = sum(received)
decoded = 1 if ones >= 2 else 0
~~~

Python numbers list entries from zero, so index 1 selects the middle bit, our position 2. Subtracting a bit from 1 flips it. The resulting list is [0, 1, 0]. Its sum is 1, so the last line selects 0. You can give the receiver the same list from the second history and the last two lines will make exactly the same decision.

## When is a majority vote certain?

1. Suppose the message was 1 and the last position flipped. Which string arrives? What makes the decoded answer the same for a flip in any one position?
2. Now suppose all we know is that 010 arrived. What could we conclude if at most one flip were possible? What could we conclude under the independent-flip model with $p=0.1$?

[Notebook source](../notebooks/04_classical_repetition.py) · [Lesson index](../README.md#reading-together) · [Next · 5. Can a helper spot a bit flip without reading the message?](05_quantum_bit_flip_detection.md)
