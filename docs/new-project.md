# Start a new project

A few sentences are enough. Leave everything else until you know it.

## 1. Make it yours

After **Use this template** and cloning, replace `README.md` with your project's name and one line about it; the dashboard uses the heading as its title. Choose your own `LICENSE`. You can delete `docs/`.

## 2. Agree on the direction

Open your agent in the repository:

> Read AGENTS.md. My idea: [a few sentences]. Draft the goal and suggest a first step.

It fills in [GOAL.md](../GOAL.md), marks its guesses, and asks at most two questions at a time. You then:

- correct **Objective**, **Scope** and **Done when**
- approve the roadmap steps; suggestions are marked `(proposed)`
- under **Project facts** in [AGENTS.md](../AGENTS.md), note the environment, the devices agents may use, and any compute limit
- under **Now**, agree a budget and a stopping condition for the first step

## 3. Work in pilots

> Create the experiment for this step. Run the first pilot, keep everything else fixed, and stop for analysis.

Each pilot settles one decision and gets a few sentences on the experiment's page. To let the agent continue alone, say how far: "Run up to three pilots within the budget, and stop if one changes the plan."

## 4. Ask a formal question

When something looks worth claiming:

> Write the question for the next pilot. Do not run it yet.

Following [the example](../experiments/example/README.md), the agent writes the question, what would decide it, the cost, and the planned figure. Check those four things. This is the cheapest moment to change your mind.

## 5. Run, check, answer

> Run it within the budget, then audit the result and write a provisional answer.

Runs go through `tools/run.py`, so failures are kept too. Answers that bear on your goal are marked **ready for review** and wait for you.

## 6. Look, then continue

```bash
python tools/dashboard.py
```

Open `dashboard/index.html`. **Ready for your review** lists what is waiting. To accept an answer, change `**So far (ready for review).**` to `**Answer.**`, or ask the agent to. In a later session, start with:

> Where does this project stand, and what would you do next?

New ideas go to **Parked** or [METHODS.md](../METHODS.md). They become work only when you add them to the roadmap.
