import pytest

from app.metrics import mrr, reciprocal_rank, success_at_k


def test_reciprocal_rank():
    assert reciprocal_rank([7, 3, 9], 7) == 1.0     # first place
    assert reciprocal_rank([7, 3, 9], 9) == 1/3     # third place
    assert reciprocal_rank([7, 3, 9], 5) == 0.0     # not found
    assert reciprocal_rank([], 5) == 0.0            # no results


def test_mrr_worked_example():
    # Query A: correct song at rank 1 -> 1
    # Query B: correct song at rank 2 -> 0.5
    # Query C: correct song missing   -> 0
    # MRR = (1 + 0.5 + 0) / 3 = 0.5
    runs = [([1, 2, 3], 1), ([4, 5, 6], 5), ([7, 8], 99)]
    assert mrr(runs) == pytest.approx(0.5)


def test_success_at_k_worked_example():
    # correct songs at rank 1, rank 3, and missing
    runs = [([1, 2, 3], 1), ([4, 5, 6], 6), ([7, 8], 99)]
    assert success_at_k(runs, k=1) == pytest.approx(1 / 3)   # only query A
    assert success_at_k(runs, k=3) == pytest.approx(2 / 3)   # A and B
    assert success_at_k(runs, k=10) == pytest.approx(2 / 3)


def test_empty_runs():
    assert mrr([]) == 0.0
    assert success_at_k([], k=10) == 0.0



def test_ndcg_worked_example():
    from math import log2

    from app.metrics import ndcg_at_k
    # correct song at rank 1 -> 1/log2(2) = 1
    # correct song at rank 2 -> 1/log2(3) = 0.631
    # correct song missing   -> 0
    runs = [([1, 2, 3], 1), ([4, 5, 6], 5), ([7, 8], 99)]
    assert ndcg_at_k(runs, k=10) == pytest.approx((1 + 1 / log2(3) + 0) / 3)
    assert ndcg_at_k(runs, k=1) == pytest.approx(1 / 3)       # rank 2 is outside the top 1
    assert ndcg_at_k([], k=10) == 0.0
