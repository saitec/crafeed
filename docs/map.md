# The map

Two drawings: every page and what's on it, and everything the site can be doing at any moment. If you add a page or a state, add it here too. The same drawings as pictures: [site map](site-map.png), [states](states.png).

## Every page

```mermaid
flowchart LR
  home(["Home"])
  home --> h1["Performance ads: the feed, and what came out"] --> h2["Strategy, creative and sales, on one shaft"] --> h3["Machines make plenty, people pick"] --> h8["The leak, the score, Monday, the second order"] --> h4["What we do"] --> h5["It worked for them"] --> h6["Founders"] --> h7["Every customer, on one table"] --> h9["Questions"] --> note{{"The note: chai, or roast my ads"}}

  home --> work["Work"]
  work --> cosmix["Cosmix, 7x"] & necesera["NeceSera, 2x"] & dressfolk["Dressfolk, 3x"] & countrybean["Country Bean, 124%"] & oddgiraffe["Odd Giraffe, 120%"] & myavni["My Avni, 40%"] & petsy["Petsy, lower CAC"]
  work --> kept["What kept working"]
  work --> ads["Every ad, by brand"]

  home --> customers["Customers"]
  customers --> quotes["Founders, in full"]
  customers --> again["What keeps coming up"]
  customers --> aisles["Every customer, by shelf"]
  customers --> stock["The actual products"]

  home --> services["Services"]
  services --> six["Paid ads, creative, Amazon, quick commerce, email and SMS, Shopify"]

  home --> how["How we work"]
  how --> fold["The feed, folded once"]
  how --> aims["What we're trying to do"]
  how --> life["How an ad grows up"]
  how --> who["Agents and humans"]

  home --> about["About"]
  about --> offices["Pune, Bangalore, Dubai"]

  home -. footer .-> reading["Reading"]
  reading --> p1["Personal brand"] & p2["Facebook or Google"] & p3["Podcast ads"] & p4["SEO"]
  home -. footer .-> questions["Questions, and the three-letter words"]
  home -. footer .-> privacy["Privacy policy"]
  home -. footer .-> terms["Terms"]
```

The note and the footer are at the bottom of every page. Old addresses still work: `#story` goes to How we work, `#results` goes to Work, `#look` and `#stack` go to the three machines.

## Everything it can be doing

```mermaid
stateDiagram-v2
  direction LR
  [*] --> Pictures: page arrives
  Pictures --> Pictures: no WebGL, everything still works
  Pictures --> Live: you touch a machine
  Live --> Pictures: graphics card lost
  Live --> [*]

  state Live {
    state "One machine" as M {
      [*] --> Picture
      Picture --> Lit: pointer on it
      Lit --> Resting: pointer leaves
      Lit --> Held: press, it winds up and glows
      Picture --> Held: touch
      Held --> Loose: let go, it overshoots
      Loose --> Resting: springs settle, it costs nothing again
      Resting --> Held: press
      Resting --> Picture: out of view and others were touched since
    }
    --
    state "The feed" as A {
      [*] --> Post
      Post --> Post: like, comment, save, play, look at a story
      Post --> Rolling: pull it, turn the wheel, or left and right arrows
      Rolling --> Post: it stops on the next one
      note right of Post: each like shows the next customer's result
    }
    --
    state "The first hello" as H {
      [*] --> Button
      Button --> Email: point at it, or press it
      Email --> Button: you leave without typing
      Email --> Mail: start chatting, the mail is written for you
    }
    --
    state "Three machines, one shaft" as A2 {
      [*] --> Still
      Still --> Running: press any one
      Running --> Running: the push reaches the next one
      Running --> Still: it settles
    }
    --
    state "One coin, two ads" as B {
      [*] --> Undecided
      Undecided --> Dramatic: press
      Undecided --> Tiramisu: press
      Dramatic --> Tiramisu
      Tiramisu --> Dramatic
      note right of Dramatic: says what the real call was
    }
    --
    state "The table" as T {
      [*] --> Tidy
      Tidy --> Thrown: drag a logo, or arrow keys
      Thrown --> Tidy: put them back
    }
    --
    state "The room" as R {
      [*] --> Light
      Light --> Dark: the switch, or the device goes dark
      Dark --> Light: the switch, or the device goes light
      note right of Dark: the buttons are quiet
    }
    --
    state "From page to page" as S {
      [*] --> There
      There --> Covered: a link, or back
      Covered --> There: the pictures are in, or a second has passed
      note right of Covered: the arrow rides along its line
    }
    --
    state "The note" as N {
      [*] --> Chai
      Chai --> Roast: choose
      Roast --> Chai: choose
      Chai --> Asking: sent with something missing
      Roast --> Asking: sent with something missing
      Asking --> Written: fixed and sent
      Chai --> Written: sent
      Roast --> Written: sent
      note right of Written: opens your own email, nothing is stored
    }
  }
```

The light switch is remembered for the next visit. Nothing else is.
