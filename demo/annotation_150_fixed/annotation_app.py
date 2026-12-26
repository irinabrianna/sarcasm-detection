"""Local sarcasm annotation tool. Python standard library only."""
import csv
import hashlib
import random
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'custom_dataset.csv'
LABELS = {'0': 'Non-sarcastic', '1': 'Sarcastic', '2': 'Uncertain'}
FIELDS = ['comment_id', 'round', 'label', 'dataset_sha256']


def load_dataset(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    required = {'comment_id', 'text', 'parent_context', 'submission_title', 'submission_text'}
    if not rows or not required.issubset(rows[0]) or len({r['comment_id'] for r in rows}) != len(rows):
        raise ValueError('Invalid dataset columns or duplicate IDs.')
    return rows


def order_for(rows, round_number):
    result = list(rows)
    if round_number != 1:
        random.Random(42 + round_number).shuffle(result)
    return result


def load_answers(path, fingerprint, ids):
    answers = {}
    if path.exists():
        with path.open(encoding='utf-8-sig', newline='') as f:
            for row in csv.DictReader(f):
                if row['dataset_sha256'] != fingerprint or row['comment_id'] not in ids or row['round'] not in ('1', '2') or row['label'] not in LABELS:
                    raise ValueError('Saved annotations do not match this dataset.')
                answers[(int(row['round']), row['comment_id'])] = row['label']
    return answers


def save_answers(path, answers, fingerprint):
    temporary = path.with_suffix('.tmp')
    with temporary.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for (round_number, comment_id), label in sorted(answers.items()):
            writer.writerow(dict(comment_id=comment_id, round=round_number, label=label, dataset_sha256=fingerprint))
    temporary.replace(path)


def context_parts(row):
    parts = []
    seen = set()
    for title, key in [('Post title', 'submission_title'), ('Post body', 'submission_text'), ('Previous message', 'parent_context')]:
        value = row[key].strip()
        normalized = ' '.join(value.split())
        if not value or normalized in seen:
            continue
        if key == 'parent_context' and normalized == ' '.join((row['submission_title'] + ' ' + row['submission_text']).split()):
            continue
        parts.append((title, value))
        seen.add(normalized)
    return parts


class AnnotationApp:
    def __init__(self, root):
        self.root = root
        self.rows = load_dataset(DATA)
        self.fingerprint = hashlib.sha256(DATA.read_bytes()).hexdigest()
        self.ids = {r['comment_id'] for r in self.rows}
        self.answers = {}
        self.round = 1
        self.review_only = False
        self.index = 0
        self.root.title('Sarcasm Annotation Tool')
        self.root.geometry('900x780')
        self.root.minsize(620, 520)
        self.root.configure(bg='#f4eff8')
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure('TFrame', background='#f4eff8')
        self.style.configure('TLabel', background='#f4eff8', foreground='#30283b', font=('Segoe UI', 11))
        self.style.configure('TButton', font=('Segoe UI', 11), padding=9)
        self.style.configure('Title.TLabel', font=('Segoe UI', 22, 'bold'))
        self.style.configure('TProgressbar', background='#a58aca', troughcolor='#e5ddee')
        self.login()

    def clear(self):
        for key in ('0','1','2','Left','Right'):
            self.root.unbind('<'+key+'>')
        for child in self.root.winfo_children():
            child.destroy()

    def login(self):
        self.clear()
        panel = ttk.Frame(self.root, padding=28)
        panel.pack(fill='both', expand=True)
        ttk.Label(panel, text='Sarcasm Annotation Tool', style='Title.TLabel').pack(anchor='w', pady=(0,20))
        ttk.Label(panel, text='Choose your annotator profile. Only your own answers will be displayed.', wraplength=600).pack(anchor='w')
        for name in ('Irina','Tudor'):
            ttk.Button(panel, text=name, command=lambda n=name:self.start(n)).pack(fill='x', pady=8)
        ttk.Label(panel, text='Two rounds: first without context, then with context.\nAnswers are saved locally after every selection.', wraplength=600).pack(anchor='w', pady=16)

    def count(self, r):
        return sum(k[0] == r for k in self.answers)

    def start(self, name):
        self.name = name
        self.review_only = False
        self.last_saved = ""
        self.path = ROOT / f'annotations_{name.lower()}.csv'
        try:
            self.answers = load_answers(self.path, self.fingerprint, self.ids)
        except Exception as e:
            messagebox.showerror('Cannot resume', str(e)); return
        self.begin_round(2 if self.count(1)==len(self.rows) else 1)

    def begin_round(self, r):
        self.round = r
        self.order = order_for(self.rows, r)
        self.index = next((i for i,row in enumerate(self.order) if (r,row['comment_id']) not in self.answers), len(self.order)-1)
        self.show()

    def show(self):
        self.clear()
        n = len(self.order)
        row = self.order[self.index]
        key = (self.round,row['comment_id'])
        panel = ttk.Frame(self.root, padding=20)
        panel.pack(fill='both', expand=True)
        ttk.Label(panel, text='Sarcasm Annotation Tool', style='Title.TLabel').pack(anchor='w')
        ttk.Label(panel, text=f'{self.name}  •  Round {self.round}/2 — '+('Without context' if self.round==1 else 'With context')).pack(anchor='w', pady=5)
        ttk.Label(panel, text=f'Comment {self.index+1}/{n}    |    {self.count(self.round)}/{n} annotated').pack(anchor='w')
        ttk.Progressbar(panel, maximum=n, value=self.count(self.round)).pack(fill='x', pady=8)
        text_frame = ttk.Frame(panel)
        text_frame.pack(fill='both', expand=True)
        text = tk.Text(text_frame, wrap='word', font=('Segoe UI',13), bg='white', fg='#30283b', padx=15, pady=14, relief='flat', height=10)
        scroll = ttk.Scrollbar(text_frame, command=text.yview)
        text.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right', fill='y'); text.pack(side='left', fill='both', expand=True)
        text.tag_configure('heading', font=('Segoe UI',11,'bold'), foreground='#7855a1')
        if self.round==2:
            for title,value in context_parts(row):
                text.insert('end',title+'\n','heading'); text.insert('end',value+'\n\n')
        text.insert('end','Comment to annotate\n','heading'); text.insert('end',row['text'])
        text.configure(state='disabled')
        ttk.Label(panel, text='Sarcastic = apparent meaning differs from intended meaning in a mocking or ironic way.\nUncertain = insufficient evidence or ambiguous interpretation.', wraplength=800).pack(anchor='w', pady=8)
        current = self.answers.get(key)
        ttk.Label(panel,text=getattr(self, 'last_saved', '')).pack(anchor='w')
        ttk.Label(panel,text='Current answer: '+(LABELS[current] if current is not None else 'Not annotated')).pack(anchor='w')
        buttons = ttk.Frame(panel); buttons.pack(fill='x', pady=8)
        self.selection = tk.StringVar(value=current if current is not None else '')
        for label, name in LABELS.items():
            ttk.Radiobutton(buttons, text=f'{label} — {name}', variable=self.selection, value=label).pack(side='left', expand=True, padx=3)
        ttk.Button(panel, text='Save answer & next', command=self.confirm_answer, state='disabled' if self.review_only else 'normal').pack(fill='x', pady=5)
        nav = ttk.Frame(panel); nav.pack(fill='x')
        ttk.Button(nav,text='← Previous',command=lambda:self.move(-1),state='normal' if self.index else 'disabled').pack(side='left')
        ttk.Button(nav,text='Next →',command=lambda:self.move(1),state='normal' if self.index<n-1 else 'disabled').pack(side='left',padx=5)
        ttk.Button(nav,text='Exit / change profile',command=self.login).pack(side='right')
        if self.review_only:
            ttk.Label(panel, text='Read-only review of Round 1. Saved labels cannot be changed here.').pack(anchor='w')
            ttk.Button(panel, text='Return to Round 2', command=self.return_to_round2).pack(fill='x', pady=4)
        elif self.round == 2 and self.count(1) == n:
            ttk.Button(panel, text='Review saved Round 1 (read-only)', command=self.review_round1).pack(fill='x', pady=4)
        if self.count(self.round)==n and not self.review_only:
            if self.round==1:
                ttk.Button(panel,text='Finish round 1 and start round 2',command=self.finish_first).pack(fill='x',pady=8)
            else:
                ttk.Label(panel,text=f'Both rounds complete! Saved: {self.path.name}').pack(anchor='w',pady=8)
        ttk.Label(panel,text='Select an answer, then press Save answer & next.').pack(anchor='w',pady=(6,0))

    def review_round1(self):
        self.review_only = True
        self.begin_round(1)
        self.index = 0
        self.show()

    def return_to_round2(self):
        self.review_only = False
        self.begin_round(2)

    def finish_first(self):
        if messagebox.askyesno('Finish round 1','Round 1 will be locked. Round 2 shows context in a different order. Continue?'):
            self.begin_round(2)

    def move(self, delta):
        self.index = max(0,min(len(self.order)-1,self.index+delta)); self.show()

    def confirm_answer(self):
        label = self.selection.get()
        if label not in LABELS:
            messagebox.showinfo('Choose an answer', 'Select one of the three labels first.')
            return
        self.choose(label)

    def choose(self,label):
        if self.review_only:
            return
        key=(self.round,self.order[self.index]['comment_id'])
        updated=dict(self.answers); updated[key]=label
        try:
            save_answers(self.path,updated,self.fingerprint)
        except OSError as e:
            messagebox.showerror('Save failed',str(e)); return
        self.answers=updated
        self.last_saved = f"Saved comment {self.index+1}: {LABELS[label]} ({label})"
        if self.index<len(self.order)-1:
            self.index+=1
        elif self.count(self.round)<len(self.order):
            self.index=next(i for i,r in enumerate(self.order) if (self.round,r['comment_id']) not in self.answers)
        self.show()


if __name__ == '__main__':
    root=tk.Tk()
    try:
        app=AnnotationApp(root)
    except Exception as error:
        messagebox.showerror('Cannot open dataset',f'{error}\nPlace annotation_app.py beside custom_dataset.csv.')
        root.destroy()
    else:
        root.mainloop()
