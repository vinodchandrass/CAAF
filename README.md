# CAAF
Compositional Action Assurance Framework for Agentic AI

Companion research code for *From Reasoning to Action: Decision Assurance, Authority Control, and Effect Verification in Agentic AI*, by Vinod Chandra S. S., University of Kerala. Manuscript prepared for WIREs Data Mining and Knowledge Discovery.

CAAF distinguishes decision justification, authority, execution conformity, contextual validity, intended effects, causal attribution, effect completeness and recovery adequacy. The studies use synthetic models and scripted ToolSandbox trajectories, not genuine LLM-generated trajectories.

## Quick checks
From the repository root, using Python 3.11:

```sh
python case_study/evaluate.py
python oracle/oracle.py oracle
```

See REPRODUCIBILITY.md for scope and limitations. This is a release candidate, not a published release. No DOI has been assigned.
