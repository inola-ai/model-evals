# Tools

`build_page.py` rebuilds the Decider results table in `models/decider/README.md`, between
`<!-- results -->` and `<!-- /results -->`, from each `metrics.json`. It reads Decider fields
(`accuracy`, `accuracy_se`, `nll`, `ece`, `left_out`) and does not build the Cordon page.
