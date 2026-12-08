string_list = ["hello world", "world is beautiful", "python is great",""]
substring = ""
result = [(string, index) for string in string_list for index in range(len(string)) if string.find(substring, index, index + len(substring)) == index]
print(result)