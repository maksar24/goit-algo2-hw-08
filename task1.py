import random
import time
from collections import OrderedDict


# ---------------- LRU Cache ----------------
class LRUCache:
    def __init__(self, capacity: int):
        self.cache = OrderedDict()
        self.capacity = capacity

    def get(self, key):
        """Повертає значення або -1, якщо cache-miss"""
        if key not in self.cache:
            return -1
        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key, value):
        """Додає пару (key, value) до кешу. Найстаріший елемент видаляється"""
        if key in self.cache:
            self.cache.move_to_end(key)
        self.cache[key] = value
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)


# ---------------- Запити без кешу ----------------
def range_sum_no_cache(array, left, right):
    """Обчислює суму без кешування"""
    return sum(array[left : right + 1])


def update_no_cache(array, index, value):
    """Оновлює елемент без кешування"""
    array[index] = value


# ---------------- Запити з кешем ----------------
cache = LRUCache(capacity=1000)


def range_sum_with_cache(array, left, right):
    """Повертає суму, використовуючи LRU-кеш"""
    key = (left, right)
    cached = cache.get(key)
    if cached != -1:
        return cached

    s = sum(array[left : right + 1])
    cache.put(key, s)
    return s


def update_with_cache(array, index, value):
    """Оновлює масив і очищує кеш для діапазонів, які містять index"""
    array[index] = value
    keys_to_delete = [k for k in cache.cache.keys() if k[0] <= index <= k[1]]
    for k in keys_to_delete:
        del cache.cache[k]


# ---------------- Генерація запитів ----------------
def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [
        (random.randint(0, n // 2), random.randint(n // 2, n - 1))
        for _ in range(hot_pool)
    ]
    queries = []
    for _ in range(q):
        if random.random() < p_update:  # ~3% запитів — Update
            idx = random.randint(0, n - 1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:  # ~97% — Range
            if random.random() < p_hot:  # 95% — «гарячі» діапазони
                left, right = random.choice(hot)
            else:  # 5% — випадкові діапазони
                left = random.randint(0, n - 1)
                right = random.randint(left, n - 1)
            queries.append(("Range", left, right))
    return queries


# ---------------- Тестування ----------------
def process_queries(array, queries, use_cache=False):
    for query in queries:
        if query[0] == "Range":
            _, L, R = query
            if use_cache:
                range_sum_with_cache(array, L, R)
            else:
                range_sum_no_cache(array, L, R)
        elif query[0] == "Update":
            _, idx, val = query
            if use_cache:
                update_with_cache(array, idx, val)
            else:
                update_no_cache(array, idx, val)


def main():
    N = 100_000
    Q = 50_000
    array = [random.randint(1, 100) for _ in range(N)]
    queries = make_queries(N, Q)

    # --- Без кешу ---
    arr_copy1 = array.copy()
    t1 = time.perf_counter()
    process_queries(arr_copy1, queries, use_cache=False)
    t2 = time.perf_counter()
    no_cache_time = t2 - t1

    # --- З кешем ---
    arr_copy2 = array.copy()
    t3 = time.perf_counter()
    process_queries(arr_copy2, queries, use_cache=True)
    t4 = time.perf_counter()
    cache_time = t4 - t3

    print(f"Без кешу : {no_cache_time:.2f} c")
    print(
        f"LRU-кеш  : {cache_time:.2f} c  (прискорення ×{no_cache_time / cache_time:.1f})"
    )


if __name__ == "__main__":
    main()
