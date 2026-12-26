# Sarcasm Detection: the role of conversational context

**Irina-Brianna Chelu-Nan · Tudor Mirea** | NLP research project

Can textual features detect sarcasm, and how does conversational context change human judgments? This project combines a supervised English sarcasm benchmark with an independently annotated Reddit sample.

## Research design

- **Benchmark:** iSarcasmEval, SemEval 2022 Task A (English). The 3,468 original development rows are audited to 3,450 usable rows; the shared stratified split is 2,760 training and 690 validation rows. The audited official test set contains 1,394 of 1,400 rows.
- **Models:** majority-class baseline, TF-IDF, ten linguistic features, and a combined representation. Logistic regression uses balanced class weights; preprocessing is fitted only on training data.
- **Feature analysis:** Mann–Whitney U with Bonferroni correction across ten features; question-mark count was the only significant feature after correction.
- **Human annotation:** 150 comments from five Reddit communities, selected from 300 candidate comments, independently judged by two annotators in two rounds (600 judgments). Round 1 shows the target only; Round 2 adds context. Three labels are used: non-sarcastic, sarcastic, uncertain.
- **Consensus:** 128 definite agreements plus 22 manually adjudicated cases. The final dataset has 98 non-sarcastic, 48 sarcastic and 4 uncertain comments; the 146 definite cases support external binary evaluation.

## Main findings

| Annotation outcome | Without context | With context |
|---|---:|---:|
| Uncertain — Irina | 35 / 150 | 4 / 150 |
| Uncertain — Tudor | 42 / 150 | 1 / 150 |
| Inter-annotator agreement | 54% | 86% |
| Cohen's kappa (all three labels) | 0.301 | 0.681 |

Irina changed 70 judgments and Tudor changed 79. The paired exact McNemar tests indicate reduced uncertainty for both annotators after Bonferroni correction.

![Cohen's kappa by annotation round](figures/kappa_by_round.webp)

| Model | iSarcasmEval sarcastic F1 | Reddit sarcastic F1 |
|---|---:|---:|
| Majority baseline | 0.000 | 0.000 |
| TF-IDF | 0.290 | 0.429 |
| Linguistic features | 0.291 | 0.368 |
| Combined | 0.328 | 0.464 |

The linguistic-only model was selected for error analysis using validation F1 (0.424), not final test results. The combined model achieved the highest observed test F1 on both samples. No retraining or tuning was performed on Reddit.

![External evaluation](figures/external_f1.webp)

## Limitations

The sample is small and the annotation rounds always occurred in the same order. Familiarity and order effects may contribute to the observed changes. Human agreement and lower uncertainty do not establish accuracy or author intent. The benchmark labels reflect author judgments, whereas Reddit labels reflect readers' interpretation. Models receive the target text only; the experiment does not establish that adding context improves machine-learning performance.

## Setup

From the repository root in a terminal:

```bash
python -m pip install -r requirements.txt
python -m nltk.downloader vader_lexicon
```

Open the root project folder in VS Code or Jupyter and select the Python environment where the dependencies are installed. Run notebooks from top to bottom. Tkinter is included in typical Windows Python installations; on Linux it may require a separate OS package.

## Credits

The research is a collaborative academic project. Irina and Tudor independently performed the two rounds of manual annotation and the project includes human consensus review. AI tools assisted with code and exploratory interpretations; the human annotation records are retained, and possible interpretations are not treated as ground truth.

Benchmark source: [iSarcasmEval — SemEval 2022 Task 6](https://github.com/iabufarha/iSarcasmEval). Reddit comments are third-party material. This study does not claim ownership of them.

## Explore the results

Start with [Public_Results.ipynb](notebooks/Public_Results.ipynb): it runs from the included aggregate data, without any social-media records. The other three notebooks retain the original research code and saved non-identifying outputs for transparency:

- [sarcasm_detection.ipynb](notebooks/sarcasm_detection.ipynb) — benchmark pipeline; obtain the official data using [data/README.md](data/README.md) if you want to rerun it.
- [annotation_analysis.ipynb](notebooks/annotation_analysis.ipynb) — human annotation analysis; full execution needs the private sample and annotations.
- [external_evaluation.ipynb](notebooks/external_evaluation.ipynb) — evaluation on the independently annotated Reddit sample; full execution needs private files.

The original per-comment text, IDs, manual labels and qualitative case details are not redistributed. The public notebook computes exact aggregate statistics and displays the recorded model metrics; it does not retrain the private Reddit experiment.

## Interactive demo

Try the original annotation and consensus-review apps with a **fictional** set of comments. See [demo/README.md](demo/README.md). Demo decisions are separate from the actual research.

The repository does not include raw benchmark or Reddit data. Do not commit any private data, row-level exports or outputs containing real comments.
