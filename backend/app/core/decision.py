class DecisionMaker:
    def __init__(self):
        pass

    def aggregate(self, dimension_results, weights, scores):
        aggregated = {}

        for dim in dimension_results:
            weight = weights.get(dim, 1.0)
            score = scores.get(dim, 1.0)

            aggregated[dim] = round(weight * score, 3)

        return aggregated

    def optimize(self, aggregated):
        return sorted(aggregated.items(), key=lambda x: x[1], reverse=True)

    def select(self, optimized):
        return optimized[0] if optimized else None