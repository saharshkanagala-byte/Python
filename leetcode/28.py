def strStr(self, haystack, needle):
    a = ''
    print(a)
    for ch, s in enumerate(haystack):
        for i, k in enumerate(needle):
            if s == k and s is not in a:
                a += s
    return 0 if a == needle else -1

print(strStr("sadbutsad", "sad"))