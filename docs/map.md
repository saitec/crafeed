# The map

Two drawings: every page and what's on it, and everything the site can be doing at any moment. If you add a page or a state, add it here too. The same drawings as pictures: [site map](site-map.png), [states](states.png).

## Every page

```mermaid
flowchart LR
  home(["Home"])
  home --> h1["The ad you can look inside"] --> h2["Every ad has layers"] --> h8["Better ways to sell than hoping: the leak, the score, Monday, the second order"] --> h3["Machines make plenty, people pick"] --> h4["What we do"] --> h5["It worked for them"] --> h6["Founders"] --> h7["Their products, and every customer"] --> h9["Questions"] --> note{{"The note: chai, or roast my ads"}}

  home --> work["Work"]
  work --> cosmix["Cosmix, 7x"] & necesera["NeceSera, 2x"] & dressfolk["Dressfolk, 3x"] & countrybean["Country Bean, 124%"] & oddgiraffe["Odd Giraffe, 120%"] & myavni["My Avni, 40%"] & petsy["Petsy, lower CAC"]
  work --> kept["What kept working"]
  work --> ads["Every ad, by brand"]

  home --> customers["Customers"]
  customers --> quotes["Founders, in full"]
  customers --> again["What keeps coming up"]
  customers --> aisles["Every customer, by shelf"]

  home --> services["Services"]
  services --> six["Paid ads, creative, Amazon, quick commerce, email and SMS, Shopify"]

  home --> how["How we work"]
  how --> fold["The feed, folded once"]
  how --> aims["What we're trying to do"]
  how --> life["How an ad grows up"]
  how --> who["Agents and humans"]
  how --> monday["The better ways, again"]

  home --> about["About"]
  about --> offices["Pune, Bangalore, Dubai"]

  home -. footer .-> reading["Reading"]
  reading --> p1["Personal brand"] & p2["Facebook or Google"] & p3["Podcast ads"] & p4["SEO"]
  home -. footer .-> questions["Questions, and the three-letter words"]
  home -. footer .-> privacy["Privacy policy"]
  home -. footer .-> terms["Terms"]
```

The note and the footer are at the bottom of every page. Old addresses still work: `#story` goes to How we work, `#results` goes to Work.

## Everything it can be doing

```mermaid
stateDiagram-v2
  direction LR
  [*] --> Still: page arrives
  Still --> Live: WebGL is there and the parts have loaded
  Still --> Still: no WebGL, the picture stays and everything still works
  Live --> Still: graphics card lost
  Live --> [*]

  state Live {
    state "One machine" as M {
      [*] --> Resting
      Resting --> Lit: pointer comes near, or keyboard focus
      Lit --> Resting: pointer leaves
      Lit --> Held: press, it winds up and glows
      Resting --> Held: touch
      Held --> Loose: let go, it overshoots
      Loose --> Resting: springs settle
      Resting --> Loose: its turn to play, one at a time
      Resting --> Asleep: off screen or covered
      Asleep --> Resting: back in view
    }
    --
    state "The ad" as A {
      [*] --> Ad
      Ad --> Creative: press
      Creative --> Strategy: press
      Strategy --> Sales: press
      Sales --> Ad: press
      note right of Creative: the four keys under it jump to any layer
    }
    --
    state "The magnifying glass" as G {
      [*] --> Wandering
      Wandering --> Following: pointer or finger
      Following --> Wandering: left alone for a moment
      Wandering --> Parked: less motion asked for
    }
    --
    state "You be the strategist" as B {
      [*] --> Undecided
      Undecided --> Fed: Feed it
      Undecided --> Fixed: Fix it
      Fed --> Fixed
      Fixed --> Fed
      note right of Fed: says what the real call was that Monday
    }
    --
    state "The room" as R {
      [*] --> Light
      Light --> Dark: lamp
      Dark --> Light: lamp
    }
    --
    state "The buttons" as S {
      [*] --> Heard
      Heard --> Quiet: speaker
      Quiet --> Heard: speaker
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

The lamp and the speaker are remembered for the next visit. Nothing else is.
