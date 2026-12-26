# Interactive annotation demo

All six comments and the example review disagreements are invented for this demo.
The original apps are preserved: a Tkinter two-round annotation interface and a Streamlit consensus review.
The names are profile buttons; no real annotations are preloaded.

From the repository root:

```bash
python demo/annotation_150_fixed/annotation_app.py
python -m streamlit run demo/consensus_app.py
```

The annotation app saves synthetic answers beside its dataset. Complete the first round to unlock context.
The consensus app saves its own decisions locally. Neither app reads the real research data.
