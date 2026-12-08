"""Retrieve a labelled example, abstaining on weak or ambiguous matches."""
import json
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

DATA = Path(__file__).parent / "data" / "examples.json"
VERSION = "1.0.0"


class Router:
    def __init__(self, corpus):
        self.teams = sorted(set(corpus) - {"review"})
        texts, owners = [], []
        for team in self.teams:
            for example in corpus[team]["train"]:
                texts.append(example)
                owners.append(team)
        self.owners = np.array(owners)
        self.encoder = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
        self.index = self.encoder.fit_transform(texts)
        self.floor, self.margin = self.tune(corpus)

    def match(self, text):
        similarities = (self.index @ self.encoder.transform([text]).T).toarray().ravel()
        scores = sorted(((float(similarities[self.owners == team].max()), team)
                         for team in self.teams), reverse=True)
        score, team = scores[0]
        return team, score, score - scores[1][0]

    def tune(self, corpus):
        samples = [(self.match(text), team) for team, splits in corpus.items()
                   for text in splits["dev"]]
        # A wrong automatic route costs four times a manual in-scope review.
        candidates = []
        for floor in (.15, .25, .35, .45, .55):
            for margin in (.05, .10, .15, .20):
                cost = 0
                for (guess, score, gap), team in samples:
                    if score < floor or gap < margin:
                        cost += int(team != "review")
                    elif guess != team:
                        cost += 4
                candidates.append((cost, -floor, -margin))
        _, floor, margin = min(candidates)
        return -floor, -margin

    def route(self, text):
        team, score, gap = self.match(text)
        accepted = score >= self.floor and gap >= self.margin
        return {"queue": team if accepted else "review", "similarity": round(score, 4),
                "margin": round(gap, 4), "model_version": VERSION}


def load_router():
    return Router(json.loads(DATA.read_text(encoding="utf-8")))
