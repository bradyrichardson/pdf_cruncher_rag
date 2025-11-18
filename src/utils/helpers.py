import itertools


def chunks(iterable, size):
  it = iter(iterable)
  chunk = tuple(itertools.islice(it, size))
  while chunk:
      yield chunk
      chunk = tuple(itertools.islice(it, size))
