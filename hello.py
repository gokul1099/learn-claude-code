class Node:
    """A simple Node class."""
    def __init__(self, data=None):
        self.data = data
        self.next = None

class LinkedList:
    """A simple LinkedList class."""
    def __init__(self):
        self.head = None

    def append(self, data):
        """Append a node to the end of the linked list."""
        if not self.head:
            self.head = Node(data)
        else:
            current = self.head
            while current.next:
                current = current.next
            current.next = Node(data)

def list_to_linked_list(lst):
    """Convert a list into a linked list."""
    linked_list = LinkedList()
    for item in lst:
        linked_list.append(item)
    return linked_list

# Example usage:
lst = [1, 2, 3, 4, 5]
linked_list = list_to_linked_list(lst)

# Print the linked list
current = linked_list.head
while current:
    print(current.data)
    current = current.next