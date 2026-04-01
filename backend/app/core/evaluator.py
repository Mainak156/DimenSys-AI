class Evaluator:
    def __init__(self):
        pass

    def score_dimensions(self, dimension_results):
        scores = {}

        for name, data in dimension_results.items():
            rep = data.get("representation", {}).get("data", {})

            confidence = rep.get("confidence", 0.5)
            value = rep.get("value", {})

            content_size = len(str(value))

            score = confidence * content_size

            scores[name] = round(score, 3)

        return scores

    def detect_conflicts(self, dimension_results):
        conflicts = []

        values = {}
        for name, data in dimension_results.items():
            rep = data.get("representation", {}).get("data", {})
            values[name] = str(rep.get("value", "")).lower()

        # simple example conflict logic
        if "risk" in values and "cost" in values:
            conflicts.append("Potential tradeoff between risk and cost detected")

        return conflicts

    def normalize(self, scores):
        total = sum(scores.values())

        if total == 0:
            return {k: 0 for k in scores}

        return {k: round(v / total, 3) for k, v in scores.items()}