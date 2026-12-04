# Diagram sources

`spec.json` describes every diagram (layers, stages, swimlanes); `generate_diagrams.py` renders them to `../../diagrams/*.png`.

```bash
pip install playwright && playwright install chromium   # once
python docs/diagrams/generate_diagrams.py
```

Icons in `icons/`: AWS and Azure architecture icons (via the `diagrams` package), [Simple Icons](https://simpleicons.org) (CC0),
[Lucide](https://lucide.dev) (ISC) and project logos. Product logos are trademarks of their owners, used only to identify the products.
