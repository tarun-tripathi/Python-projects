# Path Finder in a Maze

Visualises the Breadth-First Search (BFS) shortest-path algorithm on a maze, animated live in the terminal with Python's `curses` library.

## Features

- Animated search: you watch BFS explore the maze step by step
- Finds the shortest path from the start `O` to the end `X`
- Colour-coded walls and path
- Hard-coded maze that is easy to edit in `path_finder.py`

## How it works

BFS explores every neighbouring cell level by level using a queue, so the first time it reaches `X` is guaranteed to be along a shortest path. Each step is drawn to the terminal, and the final path is highlighted.

## Run it

```bash
python path_finder.py
```

Requires Python 3 and a real terminal (not a notebook). On Windows, first run `pip install windows-curses`.

## Concepts demonstrated

- Breadth-First Search and queues
- Grid and graph traversal
- Terminal animation with `curses`
