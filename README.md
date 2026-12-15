# ML-Projects
 
Small machine learning and AI projects, written from scratch to understand how they work inside.
 
| Project | What it is | File |
|---|---|---|
| Spam Email Classifier | Sorts emails into spam and not spam using Naive Bayes, written by hand | [`emails_classifier.py`](emails_classifier.py) |
| Tic-Tac-Toe Bot | A bot that plays Tic-Tac-Toe using the Minimax algorithm | [`minimax_python.ipynb`](minimax_python.ipynb) |
 
## Spam Email Classifier
 
No ready-made ML library is used. The classifier counts how often each word appears in spam and in normal emails, then works out how likely a new message is to be spam.
 
Ideas used in the code: splitting text into words, Naive Bayes, Laplace smoothing (so unseen words do not break the math), and working in logs to avoid tiny numbers.
 
**How to run**
 
```bash
pip install pandas
python emails_classifier.py
```
 
You need a file named `email.csv` in the same folder, with two columns: `text` (the email content) and `label` (`spam` or `ham`).
 
> The data file is not included in this repo. Use any public spam/ham email dataset, for example from [Kaggle](https://www.kaggle.com/datasets?search=spam+email).
 
## Tic-Tac-Toe Bot (Minimax)
 
A notebook that builds a 3x3 Tic-Tac-Toe game step by step: a bot that picks random moves, playing against a human, bot against bot, and the Minimax algorithm, which looks ahead at every possible move to pick the best one.
 
Open it in Colab and run it, with nothing to install:
 
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/bupoom/ML-Projects/blob/main/minimax_python.ipynb)
 
## Learn more
 
- [Naive Bayes (scikit-learn guide)](https://scikit-learn.org/stable/modules/naive_bayes.html)
- [Minimax (Wikipedia)](https://en.wikipedia.org/wiki/Minimax)
 
