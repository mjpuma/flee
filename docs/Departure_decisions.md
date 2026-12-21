# Optional departure decisions

The default `original` mode keeps FLEE's movement and routing rules. The following illustrative settings enable a departure policy for agents without a committed route.

```yaml
move_rules:
  decision_mode: blend
  enable_panic_clamp: false
  s1s2_model_params:
    alpha: 2.0
    beta: 2.0
    kappa: 5.0
    switch_threshold: 0.5
```

Use either this policy or the legacy `two_system_decision_making` trigger. Enabling both raises a configuration error. An agent can supply a nonnegative `experience_index` attribute. Its default is zero and the policy draws no random numbers.

* `sys1_only` retains the baseline departure probability as a control.
* `switch` selects the deliberative probability when the weight meets or exceeds the threshold.
* `blend` uses the weight to continuously combine baseline and deliberative probabilities.

The weight is (1 − 0.9 exp(−α × experience)) exp(−β × threat), with local threat clipped to [0, 1]. The alternative probability is logistic in κ times the drop in conflict divided by distance. Use the lowest-conflict directly linked location among open links, floor negative conflict at zero and use at least one kilometer. Equal threats yield 0.5 even at zero conflict. This can raise departures at peaceful towns. A scoring candidate does not guarantee an available destination. Normal route selection still determines the actual destination.

The optional panic clamp defaults to true for switch and blend, imposing a minimum probability of 0.95 above 0.9 conflict. Existing camp and IDP camp rules, forced town moves, existing routes and locations without open links bypass this comparison. The baseline includes FLEE's existing movement modifiers. No changes to spawning, returning home or route choice are required.
