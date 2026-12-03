import sys
import unittest

from anytree import Node, PostOrderIter, PreOrderIter, RenderTree


class PublicReproduction(unittest.TestCase):
    def test_deep_preorder(self):
        # Build upward, avoiding timing construction as traversal work.
        node = leaf = Node("leaf")
        depth = sys.getrecursionlimit() + 50
        for i in range(depth):
            parent = Node(str(i))
            node.parent = parent
            node = parent
        self.assertIs(list(PreOrderIter(node))[-1], leaf)

    def test_shallow_order_and_render(self):
        root = Node("root")
        left = Node("left", parent=root)
        Node("leaf", parent=left)
        Node("right", parent=root)
        self.assertEqual([n.name for n in PostOrderIter(root)], ["leaf", "left", "right", "root"])
        self.assertEqual(RenderTree(root).by_attr(), "root\n├── left\n│   └── leaf\n└── right")


if __name__ == "__main__":
    unittest.main()
