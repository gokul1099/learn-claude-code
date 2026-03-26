import linked_list
def get_linked_list(items):
	linked_list = linked_list.LinkedList()
	for item in items:
		linked_list.append(item)
	return linked_list