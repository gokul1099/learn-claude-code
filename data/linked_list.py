class Node(object):
	def __init__(self, value):
		self.value = value
		self.next_node = None

class LinkedList(object):

	def __init__(self):
		self.head = None

	def append(self, value):
		new_node = Node(value)
		if self.head is None: 
			self.head = new_node
		else: 
			current = self.head
			while current.next_node: 
				current = current.next_node
			current.next_node = new_node
			return self

	def __repr__(self):
		values = []
		current = self.head
		while current:
			values.append(str(current.value))
			current = current.next_node
		return ' -> '.join(values)