from pathlib import Path

import pandas as pd
import streamlit as st


st.set_page_config(page_title="Consensus review", layout="centered")
folder = Path(__file__).resolve().parent / "annotation_results"
output = folder / "consensus_labels.csv"
labels = {"0": "Non-sarcastic (0)", "1": "Sarcastic (1)", "2": "Uncertain (2)"}

review = pd.read_csv(folder / "round2_manual_review.csv", dtype=str, keep_default_na=False)
ids = review["comment_id"].tolist()
if not ids or len(ids) != len(set(ids)) or "" in ids:
    st.error("The review file needs a unique, nonempty ID for each comment.")
    st.stop()

# Keep one decision per comment, even when revisiting an earlier example.
decisions = {}
if output.exists():
    saved = pd.read_csv(output, dtype=str, keep_default_na=False)
    if (not saved["comment_id"].isin(ids).all()
            or not saved["consensus_label"].isin(labels).all()):
        st.error("The saved file contains an unknown ID or label. Check it before continuing.")
        st.stop()
    decisions = dict(zip(saved["comment_id"], saved["consensus_label"]))

total = len(ids)
pending = [i for i, cid in enumerate(ids) if cid not in decisions]
if "position" not in st.session_state:
    st.session_state.position = pending[0] if pending else total

st.title("Consensus review")
st.progress(len(decisions) / total, text=f"{len(decisions)} of {total} decisions saved")
i = st.session_state.position
if i == total:
    st.success("Review complete. All decisions are saved in consensus_labels.csv.")
    if st.button("Review saved decisions"):
        st.session_state.position = 0
        st.rerun()
    st.stop()

row = review.iloc[i]
cid = ids[i]
st.caption(f"Example {i + 1} of {total}  ·  r/{row.subreddit}  ·  {cid}")
st.markdown("**Post title**")
st.text(row.submission_title)
st.markdown("**Post body**")
st.text(row.submission_text or "No post body available.")
st.markdown("**Previous comment**")
post = row.submission_title + ("\n\n" + row.submission_text if row.submission_text else "")
if row.parent_context == post:
    st.caption("Direct reply to the post above. There is no separate parent comment.")
else:
    st.text(row.parent_context or "No previous comment available.")

with st.container(border=True):
    st.markdown("### :blue[Target comment]")
    st.text(row.text)

left, right = st.columns(2)
left.metric("Irina · Round 2", labels[row.Irina_R2])
right.metric("Tudor · Round 2", labels[row.Tudor_R2])
st.subheader("Final consensus")
st.caption(f"Saved decision: {labels[decisions[cid]]}" if cid in decisions else "No decision saved yet.")

for column, (value, label) in zip(st.columns(3), labels.items()):
    if column.button(label, key=f"{cid}_{value}", width="stretch",
                     type="primary" if decisions.get(cid) == value else "secondary"):
        decisions[cid] = value
        # Replace the CSV only after the new file has been written successfully.
        temporary = output.with_suffix(".tmp")
        try:
            pd.DataFrame(decisions.items(), columns=["comment_id", "consensus_label"]).to_csv(
                temporary, index=False
            )
            temporary.replace(output)
        except OSError as error:
            st.error(f"Decision could not be saved. Close the CSV if it is open and retry. {error}")
            st.stop()
        # Return to skipped comments before showing the completion screen.
        remaining = [j for j in pending if j != i]
        st.session_state.position = next((j for j in remaining if j > i), min(remaining, default=total))
        st.rerun()

previous, following = st.columns(2)
if previous.button("Previous", disabled=i == 0):
    st.session_state.position -= 1
    st.rerun()
if following.button("Next", disabled=i == total - 1 and bool(pending)):
    st.session_state.position += 1
    st.rerun()
