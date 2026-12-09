# Eggcyclopedia of Wood

A personal project to document my collection of wooden eggs.

## Building

### 1. Update tree species data

The source file `trees.json` is edited by hand to include new tree species and to set prefered common names that override those from the USDA data dump in `usda_db_2024-12-02.csv.gz`. This file is processed to produce `trees_processed.py` with `update_trees.py -l`.

The same script is then used to look up data for higher taxa and produce an HTML classficiation table with `update_trees.py -c`. Both may be run together:

```
> ./update_trees.py -l -c
INFO:Read 37 trees from trees.json
INFO:Read 39 trees from trees_processed.json
INFO:No new data, not updating trees_processed.json
INFO:Read 69 taxa from higher_taxa_processed.json
WARNING:Need to lookup {'Buxales': '5939628'}
WARNING:GBIF does not have common/vernacularName for Buxales (key=5939628)
INFO:Writing higher taxa data to higher_taxa_processed.json
INFO:Writing src/_includes/class_table.html...
```

Notes:
1. `trees_processed.json` may end up with more tree species than `trees.json` because each root of a cross is included. E.g. Tilia ×europaea is a cross between Tilia cordata and Tilia platyphyllos so the latter are added by processing.

### 2. Egg pictures

See `docs/photos` and `docs/photos/README.md`

FIXME - switch to binomial names for photos?

### 3. Build website

```
> ./build_website.py
...
```

FIXME - this seems to duplicate generation of classification table. Best here? Remove in `update_trees.py`?

### 4. Local test

```
> ./test_server.sh 
Serving HTTP on 127.0.0.1 port 8000 (http://127.0.0.1:8000/) ...
```