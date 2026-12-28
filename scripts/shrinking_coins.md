# The Case of the Shrinking Coins (target length about 1:30)

The user's own script. Use it word for word. The narrator reads the dialogue too.

## Script

In this town everyone gets paid for doing something bad. Skip the line at the bakery? Five coins. Paint a mustache on
the park statue? Twenty-five.

Every morning, the Banker, a smiling man in a shiny purple vest, rolled his cart down Main Street handing out coins.
"Excellent mischief, Pennyworth!" he'd sing.

Everyone loved him, except Mina, age eleven, who loved numbers more.

One Tuesday, she circled something in her notebook. The stink bomb in the town hall used to pay 50 coins. Now it paid
40.

"Money doesn't just vanish," she told her best friend Theo. "It goes somewhere."

That night, she crept to the bank and peeked through a window. The Banker was chuckling over a giant ledger. "Every
bad deed pays me in the end," he said.

Mina gasped. A floorboard squeaked.

The Banker spun around, and Theo was standing right beside him. "He promised me free jelly donuts," Theo whispered. "I
didn't think it would hurt anyone."

"It's hurting everyone!" Mina said. "We don't trust each other anymore!"

Theo's face fell. Then he grabbed the vault lever and slammed the door shut with the Banker inside.

By morning, the whole town gathered as Mina held up the ledger. "He took a cut of every coin. He wanted us to be bad."

Pennyworth voted on a new rule: coins would now be paid for helping, like fixing fences, sharing lunch, or returning
lost mittens.

The Banker got a broom and a plain gray vest.

And every morning, Mina and Theo rolled the cart down Main Street, singing: "Excellent kindness, Pennyworth!"

## Notes for the next session

- The script is 263 words. In the saved Adam voice (`my_settings.json`, `--target 0`) that comes to about 75–85 s.
  The user wants about 1:30, so check the length after `voice` and tell the user before drawing anything. Lowering
  `voice.tempo` slightly would bring it closer.
- Places that already exist:
  - `school_front`: a street to use as Main Street, and the town gathering.
  - `park`: the statue. The `statue_broken` prop exists; a whole statue still needs making.
  - `school_hall_night` or `baseplate_night`: night mood.
  - `dining_room` and `doctor_office`: indoor rooms.
- Places to build: the bakery (a counter and a queue), the bank inside (a desk, the giant ledger, a vault door with a
  lever), and the town hall (or reuse `school_front`).
- Props to build:
  - coins, a coin pile, and the coin cart
  - the giant ledger, Mina's notebook, a stink bomb, jelly donuts
  - a broom, a fence, mittens, a lunch box
  - a "+5 / +25 / 50 -> 40" sign
  - The Banker needs a purple vest, then later a plain gray vest. The `mayor` cast member already wears a purple vest.
- Cast:
  - Mina: an 11-year-old girl who loves numbers.
  - Theo: her best friend.
  - The Banker.
  - Townsfolk.
- Run the full review loop: `check`, then quick review sheets, then fix, then `preview`. The user wants every frame
  checked, as with the lie story.
