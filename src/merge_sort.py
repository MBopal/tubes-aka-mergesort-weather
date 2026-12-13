"""Merge Sort iteratif (bottom-up) dan rekursif (top-down).

Kedua versi mengurutkan list record ``(suhu, idx, label)`` secara in-place
berdasarkan kunci ``record[0]``, bersifat stabil, dan memakai fungsi ``merge``
serta satu buffer bantu berukuran n yang sama agar perbandingan adil.
"""


def merge(arr: list, buf: list, lo: int, mid: int, hi: int) -> int:
    """Gabungkan ``arr[lo:mid]`` dan ``arr[mid:hi]`` yang sudah terurut.

    Mengembalikan banyaknya operasi dasar (perbandingan kunci), yaitu tepat
    satu perbandingan pada setiap iterasi loop utama (``k - lo``).
    """
    buf[lo:hi] = arr[lo:hi]
    i, j, k = lo, mid, lo
    while i < mid and j < hi:
        # Gunakan '<' (bukan '<=') agar saat kunci sama, elemen kiri diambil lebih dulu (stabil).
        if buf[j][0] < buf[i][0]:
            arr[k] = buf[j]
            j += 1
        else:
            arr[k] = buf[i]
            i += 1
        k += 1
    comparisons = k - lo
    # Sisa elemen kanan (arr[j:hi]) belum tertimpa; cukup salin sisa elemen kiri.
    arr[k : k + mid - i] = buf[i:mid]
    return comparisons


def merge_sort_iterative(arr: list, merge_fn=merge) -> list:
    """Urutkan ``arr`` dengan Merge Sort bottom-up (iteratif)."""
    n = len(arr)
    buf = [None] * n
    width = 1
    while width < n:
        for lo in range(0, n - width, 2 * width):
            mid = lo + width
            hi = min(mid + width, n)
            merge_fn(arr, buf, lo, mid, hi)
        width *= 2
    return arr


def merge_sort_recursive(arr: list, merge_fn=merge) -> list:
    """Urutkan ``arr`` dengan Merge Sort top-down (rekursif)."""
    buf = [None] * len(arr)

    def sort(lo: int, hi: int) -> None:
        if hi - lo <= 1:
            return
        mid = (lo + hi) // 2
        sort(lo, mid)
        sort(mid, hi)
        merge_fn(arr, buf, lo, mid, hi)

    sort(0, len(arr))
    return arr


def count_comparisons(sort_fn, data: list) -> int:
    """Hitung total operasi dasar (perbandingan kunci) C(n) pada salinan ``data``."""
    total = 0

    def counting_merge(arr: list, buf: list, lo: int, mid: int, hi: int) -> int:
        nonlocal total
        cmp_count = merge(arr, buf, lo, mid, hi)
        total += cmp_count
        return cmp_count

    sort_fn(list(data), counting_merge)
    return total


ALGORITHMS = {
    "iteratif": merge_sort_iterative,
    "rekursif": merge_sort_recursive,
}
