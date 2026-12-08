#!/usr/bin/env python3
"""Eggcyclopedia of Wood Builder.

Open tree of life web APIs:
https://github.com/OpenTreeOfLife/germinator/wiki/Open-Tree-of-Life-Web-APIs

Python code:
https://opentree.readthedocs.io/en/latest/notebooks.html

Examples:
https://github.com/snacktavish/OpenTree_SSB2020/blob/master/notebooks/DEMO_OpenTree.ipynb
"""
import argparse
from contextlib import redirect_stdout
import io
import logging
import re

from opentree import OT

from eggcyc import Trees


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Eggcyclopedia of Wood - Species Data Processing",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)

    parser.add_argument("--lookup", "-l", action="store_true",
                        help="run lookup on anything not already in processed")
    parser.add_argument("--lookup-all", "-L", action="store_true",
                        help="run lookup on raw data (don't use processed at all)")
    parser.add_argument("--tree", "-t", action="store_true",
                        help="generate tree")

    files_group = parser.add_argument_group(title="File locations")
    files_group.add_argument("--trees-file", default="trees.json",
                             help="JSON file with starting list of tree species, only read")
    files_group.add_argument("--trees-processed-file", default="trees_processed.json",
                             help="JSON file with processed and augmented tree data, updated by this code")
    files_group.add_argument("--tree-of-life-text-file", default="trees_tree_of_life.txt",
                             help="Text file to output tree of life to, overwritten with each run")
    files_group.add_argument("--tree-of-life-html-file", default="src/_includes/tree_of_life.html",
                             help="Text snippet file to output tree of life to, overwritten with each run")

    args = parser.parse_args()
    return args


def main():
    """CLI handler."""
    args = parse_args()

    if args.lookup or args.lookup_all:
        trees = Trees(filename=args.trees_file)
        trees.expand_crosses()
        if args.lookup:
            trees_processed = Trees(filename=args.trees_processed_file)
            # Warn if any trees in processed are not in the source trees file
            trees_processed.missing_from(trees)
            trees.merge_data_from(trees_processed)
        trees.lookup_common_names()
        trees.lookup_ott_ids()
        trees.lookup_gbif_ids()
        if args.lookup and trees.trees == trees_processed.trees:
            logging.info("No new data, not updating %s", args.trees_processed_file)
        else:
            trees.write_tree_list()
    else:
        trees = Trees(filename=args.trees_processed_file)

    if args.tree:
        ott_ids = trees.extract_ott_ids()
        # Get the synthetic tree from OpenTree
        output = OT.synth_induced_tree(ott_ids=ott_ids, label_format='name_and_id')
        # Get ASCII tree with labels "name (common name)"
        # FIXME - How to get and ASCII tree without grabbing it from print_plot?
        buf = io.StringIO()
        with redirect_stdout(buf):
            output.tree.print_plot(width=100)
        t = buf.getvalue()
        # Add common names by replacing ott ids
        for species in trees.trees:
            if "ott_id" not in trees.trees[species] or "common_name" not in trees.trees[species]:
                continue
            t = re.sub(" ott" + str(trees.trees[species]["ott_id"]) + r"\b", " (" + trees.trees[species]["common_name"] + ")", t)
        # Write tree of life outputs
        with open(args.tree_of_life_text_file, 'w', encoding="utf-8") as fh:
            fh.write(t)
        with open(args.tree_of_life_html_file, 'w', encoding="utf-8") as fh:
            # FIXME - Need to do something sensible
            # treefile = "outfile.tree"
            # output.tree.write(path = treefile, schema = "newick")
            fh.write("<pre>\n" + t + "</pre>\n")
        logging.info("Have written tree of life to %s and HTML version to %s", args.tree_of_life_text_file, args.tree_of_life_html_file)


if __name__ == "__main__":
    main()
