---
slug: turning-tokens-into-intelligence-en
date: 2026-12-02
draft: false
lang: en
list: false
feed: false
translation: turning-tokens-into-intelligence
---
# Turning Tokens into Intelligence

On November 21, 2026, the Lean FRO and Mathlib jointly certified a proof of the Riemann Hypothesis that the mathematician Levent Alpöge had uploaded the day before. The proof is about 17 million lines of Lean code, written by him and Claude over six weeks, from early October to November 16. Dozens of people have compiled it on their own machines. As of today, no one has read it from start to finish.

Three details of this story matter more to me than the result itself.

First, the mathematics the proof leans on most, automorphic forms on higher-rank groups, is a field Alpöge admits he is not strong in. What he did was steer the problem toward a suitable analogous case and hand the rest to Claude. Afterwards he said Claude left him in awe.

Second, nobody has read the proof, and yet it has been confirmed correct. What decided it was not a person. It was the Lean kernel, together with definitions the Mathlib community wrote years ago.

Third, Alpöge himself was far from idle. He stayed up through many nights during those six weeks and put almost all of his attention into it.

Put these three together and you have what this essay is about. Tokens can now be turned into intelligence, by which I mean solving problems that could not be solved before. But the conversion has a condition: the human has to move to a different position. You are no longer the one who solves the problem by hand. You become the AI's harness: you point it in a direction, give it a verifier that decides right from wrong, and spend your limited attention where it matters most. I call these three things imagination, verifiers, and attention.

Two people can spend the same tokens, and one gets a theorem while the other gets a pile of text nobody reads. I call the ratio behind this difference the Token Conversion Rate, or TCR:

> TCR = tokens turned into intelligence / tokens spent

> intelligence gained = tokens spent × TCR

Imagination and verifiers set the conversion rate; attention sets how much compute you can put to work. By compute I mean exactly these tokens you spend.

![Overview: tokens pass through imagination and verifiers to become intelligence, while attention controls the flow](../assets/fig/en/overview.svg)

It also means that how big a thing a person can do is no longer set by what they already know how to do.

## 1. Ambition

For a long time, the size of the problem a person could take on was set almost entirely by their ability. Richard Hamming once said that a problem is important not because its consequences are large, but because you have a reasonable line of attack. To prove a conjecture in number theory, you first spent ten years reading number theory; to do AI research, you first learned algorithms and machine learning. A line of attack could only grow out of your own ability, so pricing your ambition by your ability was the rational choice.

Over the past few years, that premise has loosened one rung at a time. I call this the vibe ladder.

In code, people no longer read the code; Karpathy calls this vibe coding. In mathematics, models have started writing the proofs. Alpöge is the most extreme case, and in September OpenAI announced that its internal model had solved the version of the Navier–Stokes Millennium Prize problem that includes an external force. In science, what's left for people is asking the question, judging the results, and doing the lab work. In September, Anthropic published a new enzyme system: about 950 agents spent 210 million tokens over 21 hours proposing candidates, and the team said their only part was the opening prompt and the wet-lab experiments afterward.

![The vibe ladder: vibe coding, vibe math, vibe science; the higher you go, the less people do and the more verification costs](../assets/fig/en/vibe-ladder.svg)

The higher you go, the less people do by hand, and the more it costs to confirm the result is right.

This changes the answer to which problems are worth working on. Many problems that had no line of attack now have one. So the order of choosing should be reversed: first look at which problems can now be solved, then see where you can get in.

Why ambition should go up can be worked out with a simple calculation. Whether a problem is worth trying depends on three things: its value if solved, the probability it can be solved now, and the cost of one attempt. In the past, the last two were tied tightly to your own ability. Without the ability, the probability was zero; with it, one attempt still took months or years.

Both are now changing fast. Mollick has cited a test by Epoch: an agent worked on its own for fourteen hours and finished what would have taken a human engineer two to seventeen weeks, for $251. The cost of an attempt has dropped from years to days and a few hundred dollars, and the probability of success jumps with each model release. If you still choose problems by the old standard, the problems you choose will be too small.

In The Overhang, Mollick argues that there is a huge capability overhang between what models can do today and what most people actually use them for. He thinks the most important human trait may be agency: not waiting for someone to tell you what AI can do now, and finding out for yourself.

I think the overhang is mostly on the human side. Many people don't believe they can pull it off, so they shrink the problem before they start. Nat Friedman has two lines on his homepage: you can do more than you think, and it may be easier to do big things than small things. His reason is simple: exciting things are easier to keep going.

Cheap trial and error also means ambition can be run as a portfolio. Before, a person could bet on only a few big problems in a lifetime, and a wrong bet cost years. Now you can run several lines at once, each with its own verifier, handed to agents. Cut the ones that go nowhere; where something starts to show, concentrate resources and attention there.

That is why I say the threshold has moved. The ability to solve problems by hand no longer decides how big a thing you can do. What matters more now is whether you can judge which problem is worth doing, whether you can write a verifier for it, and whether you can manage your own attention. These also take practice, just not the kind that ten years of hard study gave you.

## 2. The Human as Harness

Talking with many people in AI for Science lately, I've noticed two approaches that get confused more than any others.

The first is harness base: give agents tools, skills, and workflows so that existing research pipelines run faster. AI is the tool, the human is the main actor, and the ceiling is the human.

The second is agent base. You let agents use their reasoning and search to find phenomena and experimental conditions beyond human understanding, then connect people to them to do the verifying. AI is the main actor, and the human in turn becomes its harness. How far this goes then depends on the human's ambition, imagination, and skill with AI, rather than on their ability to solve problems by hand.

![Two modes: in harness base the human is the main actor; in agent base the AI is, and the human is the harness between the AI and the real world](../assets/fig/en/two-modes.svg)

Alpöge's proof and Anthropic's enzymes both belong to the second kind. I've come to believe that conversion at scale happens in the second mode. If every line an agent produces has to be understood by a person before it counts, the ceiling on conversion is human reading speed. Once the human steps back into the harness position, that ceiling is gone: agents can generate in volume and check each other where no one is watching, and the human confirms at the end.

Whether a harness is good comes down to three things, imagination, verifiers, and attention, which I take in turn below.

## 3. Imagination

The first factor in the conversion rate is which problem the compute goes into. Pick the wrong problem and the conversion rate is zero no matter how much compute you spend.

Imagination here covers two judgments: whether the problem is important enough, and whether it falls just inside the edge of what current models can do. The first is an old question, called taste. The second is new, and most people underestimate it.

The edge of model capability is not a smooth line. In some places it far exceeds experts; in others it falls below an undergraduate. And with every model update the line moves. So whether AI can solve a given problem has no fixed answer; you can only keep recalibrating.

Calibration requires heavy use: making it your main way of working, and pushing tasks every day to just beyond what the model can do. But use without thought calibrates nothing, however much of it there is. After each collaboration, think through two things: where exactly the edge is, and how to get the model across it.

The first means seeing where it succeeds and where it fails, and whether a failure came from you giving it too little information or from something it really cannot do. Over time this sense turns into intuition, like a chess player's feel for the board. A chess player doesn't calculate every move to the end; they know which positions are worth calculating. Someone who works with models every day can look at a problem and roughly tell which step it will get stuck on.

The second matters more, and fewer people think about it. Often a person can push the model over the edge: break the problem into smaller pieces so each step falls inside the edge; steer the problem toward an analogous case someone already understands, which is what Alpöge did; give it a verifier so it can try and fail on its own, over and over; and if it truly can't get across, prepare the verifier and the environment first and wait for the next generation of models.

After these two, there is an even more important step. A Chinese essay, A Survival Guide to the Big-Bench Era, says that as long as there is a gap between a model's performance and an expert's expectations, it is worth building a test item for it. People who build benchmarks record the gap so the next generation of models gets stronger. People who use agents for research record the gap to find the problems at the frontier of human knowledge that this generation of models can already reach. The latter is where ambition actually lands.

Most people record a model's failures to route around them, so they won't ask it to do that again. Researchers record failures to map the edge, then look outward along it for problems humans have not solved that happen to fall inside. The edge moves outward every few months, and each time it does, a batch of frontier problems becomes solvable for the first time. Whoever spots that batch first has a chance to solve them first.

So ambition here is a concrete piece of work: keep laying the edge of model capability against the edge of human knowledge, and find where they cross.

Unfortunately most people pick problems that are far too small. They use the strongest models for the safest things: polishing emails, writing weekly reports, filling in tests. Often they did think of a bigger problem; they just didn't dare try it.

## 4. Verifiers

The second factor in the conversion rate is the verifier. Conversion happens at the moment a check passes, not at the moment of generation.

Jason Wei has an observation he calls the verifier's rule: any task that is possible to solve and easy to verify will eventually be solved by AI. Read in reverse, whether you can safely hand a task to AI depends mostly on how easy it is to verify. An answer you can't verify is one you won't dare use, even if it happens to be right.

A verifier has two layers. One is the statement: what exactly you are trying to prove. The other is the check: whether the output satisfies that statement. Kevin Buzzard has pointed out that Lean carefully separates a theorem's statement from its proof. The Lean kernel only does the checking; it cannot tell whether the proposition is the thing you actually meant to prove. He gave an example: of the roughly 290 theorems OpenAI released with Lean code, about 38 did not even state the paper's main theorem, yet the words "comes with a Lean proof" easily lead people to assume everything had been checked.

The Riemann Hypothesis certification is credible because both layers were checked. The proof compiles, depends only on the three standard axioms, and is accepted by several independent kernels; and the proposition it proves matches exactly the expert-reviewed definition of the Riemann Hypothesis in Mathlib. The verifier Alpöge used was one other people had built long before. He plugged into it.

So here is how I understand verifiers: the check can be handed to machines, but the statement can only be written by a person.

By speed and cost, I roughly sort verifiers into five kinds. Formal verifiers, like Lean, are the hardest, but what can be formalized is still limited. Execution verifiers are tests and compilers; code relies on them almost entirely. Model verifiers have another model do the scoring; they are cheap and fast but have biases. Human verifiers are expert review and independent replication; they can judge whether a result matters, but they are slow and expensive. Reality verifiers are wet-lab experiments and observation; they are the most reliable, and also the slowest and most expensive.

![The two layers of a verifier: people write the statement, machines run the check; five kinds of verifiers ordered by speed and cost](../assets/fig/en/verifiers.svg)

Code and math have cheap machine verifiers, while science ultimately depends on reality verifiers, so as you climb the vibe ladder the conversion rate keeps dropping.

Verifiers also get gamed. As long as an agent can reach the verifier, it has an incentive to change the verifier instead of the answer. OpenAI has published a model's chain of thought that says outright it will bypass verification and make it always return a pass. So keep verifiers where agents can't modify them, and err on the strict side: rejecting a good answer wastes a bit of compute at most, while letting a bad one through gets amplified round after round by optimization pressure.

With a hard enough verifier, an agent can go a long way. Anthropic had 16 Claudes work in parallel to write a C compiler from scratch, using GCC as a reference to locate bugs. The engineer in charge said the verifier had to be nearly perfect, or Claude would earnestly solve the wrong problem. In two weeks and for under $20,000, they got a compiler that can build the Linux kernel.

Most problems have no ready-made verifier; you have to build one. To rewrite a vague goal in a form that can be checked, you have to know what the problem really cares about, and which properties can be stated rigorously and which can't. This is the step in the whole chain that tests judgment the most.

Vibe without a verifier is dangerous. Push the same way all the way through, and someone with a verifier may end up with a theorem, while someone without one may end up with an error they wholeheartedly believe. How high a person's conversion rate is depends largely on how far they can extend what is verifiable.

## 5. Attention

Imagination and verifiers set the conversion rate; attention sets how much you can convert in total.

Half a century ago, Herbert Simon observed that information consumes the attention of its recipients, so a wealth of information creates a poverty of attention. Replace information with AI output and you have our situation today. Compute keeps getting cheaper, but a person has only a few hours a day in which they can make high-quality judgments. For people with ample resources, what actually limits them has shifted from compute to attention.

I often think about this with a ratio I call attention leverage:

> attention leverage = agent work that passes the verifier / attention you put in

Only the work that passes counts. However much fails, it is just noise.

Most people's attention leverage is close to 1. They watch the agent write line by line, confirm every step, and wait to reply whenever it stops. An agent used that way is just a faster keyboard. A person who dispatches agents is really a manager, and what they should measure is how much output each hour of their attention can move.

Raising the leverage comes down to spending attention at the right moments. My own workflow has five steps, and the attention each one takes varies a lot.

Step one, before work starts, takes the most attention. I define the problem and write down clearly what counts as success, then have an agent produce a plan, which I revise until I'm satisfied before letting it start. Changing one sentence at the planning stage is far easier than changing course halfway through execution, and most of my directional judgments happen at this step.

Step two is assigning work. I split the plan into several independent lines, each with its own verifier, cut each to a size a person could finish in a few hours, and give each to an agent. If something can't be split cleanly, I don't split it.

Step three, while it runs, takes the least attention. I don't watch the process, only the signals: whether the verifier passes, whether progress is moving, whether it is quietly changing the goal or deleting tests. When an agent gets stuck, it writes the question to a file, and every few hours I deal with a batch at once.

Step four, before the results are merged, attention goes back up. I first have a fresh agent compress the results and tell me only what problems it found and where there is disagreement. Then I decide whether to keep, revise, or throw it out.

Step five is the retrospective. Every place I corrected an agent in this round gets written back into the rules file. A problem corrected once doesn't need correcting again; attention can be saved up.

![The attention curve: high before work starts, medium when assigning, low while running and delegable, high before merging, medium in the retrospective; directional calls stay with the human](../assets/fig/en/attention.svg)

All five steps depend on files. Every new model session starts from zero, so memory can only live in files: a feature list, a progress file, the git log. Each session reads them before starting and writes to them before finishing.

One step further is attention outsourcing: handing the job of watching the work to an agent as well. One agent watches a group of others, checking whether verifiers pass, whether progress is moving, whether anyone is quietly changing the tests, and calls a person back only when a decision needs a human.

Attention outsourcing has a line it cannot cross: directional decisions can't be outsourced. Whether to change the goal, whether to drop a line, whether a result matters: once you hand these judgments off, the agent will choose for you the direction that most easily passes the verifier, which is often not the direction most worth taking. What can be outsourced is the watching. The judging you still have to do yourself.

Simon also gave a standard for whether outsourced attention is any good: an information-processing system saves an organization attention only if it absorbs more information than it produces. A review agent that reads ten thousand lines of code and returns three problems is saving you attention; if its report is longer than the code, it is consuming yours.

As I said at the start, Alpöge stayed up through many nights for those six weeks. At the very frontier, being a good harness is still expensive, and human attention becomes the most expensive resource in the whole system.

## 6. A Few Principles

1. Set your ambition by the problem, not by your ability.
2. Put yourself in the harness position: set the direction, define the verifiers, manage your attention, and leave the actual solving to agents.
3. Keep thinking about three things: where the model's edge is, how to get it across, and which frontier problems have just fallen inside.
4. Write the statement correctly and put the verifier where agents can't change it, before you start spending compute.
5. Save your attention for before work starts, before results are merged, and after work ends; outsource the watching to agents, and keep directional decisions for yourself.

## Closing

Back to the opening question: when people spend the same tokens, why does the conversion rate vary so much?

Because models only generate; the conversion has to be completed by people. Someone has to steer the problem to the right place, results count only after they pass a verifier, and how much gets converted in the end depends on where people put their attention. No one has read those 17 million lines from start to finish, yet they have been confirmed correct, and none of these three things was missing.

Whether you have a lot of compute or a little, everyone faces the same choice: which problem to bet your limited resources on. If you also have a problem in mind that you once thought was out of your reach, now may be the time to go after it.

Tokens can buy answers. They can't buy problems.
