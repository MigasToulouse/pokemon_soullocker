# Run states

What a run can be in, and which mode takes it from one state to another. The [overview](../functional/overview.md#state-machine) says which modes work in each.

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 50, "rankSpacing": 80}}}%%
flowchart LR
    clean(["No run"]) -->|init_run creates<br/>the folders| unf(["Unfinished run"])
    unf -->|end_run| clean
    unf -->|init_run saves<br/>run_config.json| between
    subgraph ready["Run ready"]
        between(["Between gyms"]) -->|gym_start<br/>saves the team| started(["Gym started"])
        started -->|gym_finish<br/>marks + and #| between
        n1["box and encounters<br/>work and don't<br/>change it"] -.- between
        n2["box, encounters and<br/>the menu remind it.<br/>gym_start only with<br/>the same leader"] -.- started
    end
    ready -->|end_run| clean
    classDef info fill:#f9a82526,stroke:#f9a825,stroke-dasharray:4 3
    class n1,n2 info
```

The modes work out the state of a run from the files of each run every time a mode starts: nothing else keeps the state. What decides each state in the code:

| State | Decided by | Checked in |
|---|---|---|
| No run | No `<name>_run_generated` folder (`paths.runs`) | `cli.check_active`, `run_config.load` (stops: use init_run) |
| Unfinished run | The folder, without `run_data/run_config.json` | `run_config.load` (stops: use end_run, then init_run) |
| Between gyms | A valid `run_config.json` whose `progress.started` is `null` or missing | `gym_finish.run` (stops: no gym to finish) |
| Gym started | `progress.started` = the leader whose team gym_start saved | `gym_start.run` (only that leader), `lists.remind_started` (box, encounters), `run_config.started_gym` (the menu) |

- **`run_config.json` is written last** by init_run, so a run interrupted before it stays unfinished, and only end_run works on it.
- **`progress.started` is the only state kept on purpose.** It's in `run_config.json` and not in the Excel lists because the menu reads it without openpyxl. gym_finish clears it even when the team was emptied by hand, so a run is never stuck in a started gym.
- **Box and encounters don't change the state:** they work in both, and only remind the players while a gym is started.
- **Every leader with a saved team** doesn't make a state of its own: the run stays between gyms, and gym_start stops because `lists.next_leader` gives `None`.
