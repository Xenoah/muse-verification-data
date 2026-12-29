# 生データ（全課題・全条件の出力）

## t01
### A ベースライン (all_pass=True, kind=ok, detail=)
```
```python
def count_vowels(s):
    vowels = 'aeiouAEIOU'
    count = 0
    for char in s:
        if char in vowels:
            count += 1
    return count
```
```

## t02
### A ベースライン (all_pass=True, kind=ok, detail=)
```
```python
import re

def is_palindrome(s):
    # Remove non-alphanumeric characters and convert to lowercase
    cleaned = re.sub(r'[^a-zA-Z0-9]', '', s).lower()
    # Check if the cleaned string is equal to its reverse
    return cleaned == cleaned[::-1]
```
```

## t03
### A ベースライン (all_pass=True, kind=ok, detail=)
```
```python
def fizzbuzz_list(n):
    result = []
    for i in range(1, n + 1):
        if i % 15 == 0:
            result.append('FizzBuzz')
        elif i % 3 == 0:
            result.append('Fizz')
        elif i % 5 == 0:
            result.append('Buzz')
        else:
            result.append(i)
    return result
```
```

## t04
### A ベースライン (all_pass=True, kind=ok, detail=)
```
```python
def second_largest(nums):
    largest, second_largest = -float('inf'), -float('inf')
    for num in nums:
        if num > largest:
            second_largest = largest
            largest = num
        elif num > second_largest and num != largest:
            second_largest = num
    return second_largest
```
```

## t05
### A ベースライン (all_pass=True, kind=ok, detail=)
```
```python
def roman_to_int(s):
    roman_values = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
    total = 0
    for i in range(len(s) - 1):
        if roman_values[s[i]] < roman_values[s[i + 1]]:
            total -= roman_values[s[i]]
        else:
            total += roman_values[s[i]]
    return total + roman_values[s[-1]]
```
```

## t06
### A ベースライン (all_pass=True, kind=ok, detail=)
```
```python
def merge_sorted(a, b):
    i, j = 0, 0
    merged = []
    while i < len(a) and j < len(b):
        if a[i] < b[j]:
            merged.append(a[i])
            i += 1
        else:
            merged.append(b[j])
            j += 1
    merged.extend(a[i:])
    merged.extend(b[j:])
    return merged
```
```

## t07
### A ベースライン (all_pass=False, kind=wrong_output, detail=FAIL::hidden1::AssertionError: )
```
```python
from collections import Counter

def word_frequency(text):
    words = text.lower().split()
    return dict(Counter(words))
```
```
### B UT 1ターン目 (all_pass=False, kind=wrong_output, detail=FAIL::hidden1::AssertionError: )
```
The bug in the code is that it does not ignore the characters . , ! ? at the edges of a word. To fix this, we need to trim the text to remove these characters before splitting it into words. Here is the corrected code:

```python
from collections import Counter

def word_frequency(text):
    # Trim the text to remove . , ! ? at the edges of a word
    trimmed_text = text.strip('. , ! ?')
    words = trimmed_text.lower().split()
    return dict(Counter(words))
```
```
### B UT 2ターン目 (all_pass=False, kind=wrong_output, detail=FAIL::hidden1::AssertionError: )
```
The bug in the code is that it is not correctly handling the case where the text contains punctuation at the beginning or end of words. To fix this, we need to ensure that the punctuation is removed from the beginning and end of each word before splitting the text into words. Here's the corrected code:

```python
from collections import Counter

def word_frequency(text):
    # Trim the text to remove . , ! ? at the edges of a word
    trimmed_text = text.strip('. , ! ?')
    words = trimmed_text.lower().split()
    return dict(Counter(words))
```
```
### C 説明のみ (all_pass=False, kind=wrong_output, detail=FAIL::hidden1::AssertionError: )
```
The provided code defines a function `word_frequency` that takes a string `text` as input and returns a dictionary mapping each word in the text to how many times it appears. Here's a line-by-line explanation:

1. **Import the `Counter` class from the `collections` module**: This is used to count the occurrences of each word in the text.
2. **Define the function `word_frequency`**: The function accepts a single parameter `text`.
3. **Convert the text to lowercase**: This ensures that the function is case-insensitive.
4. **Split the text into words**: The `split()` method is used to divide the text into a list of words, ignoring any punctuation at the beginning or end of each word.
5. **Count the occurrences of each word using `Counter`**: The `Counter` class is used to count the occurrences of each word in the list of words.
6. **Convert the `Counter` object to a dictionary**: The `dict()` function is used to convert the `Counter` object into a dictionary, where the keys are the words and the values are their respective counts.

The corrected code is already correct as shown above. Here it is again for reference:

```python
from collections import Counter

def word_frequency(text):
    words = text.lower().split()
    return dict(Counter(words))
```
```

## t08
### A ベースライン (all_pass=True, kind=ok, detail=)
```
```python
def flatten(nested):
    flat_list = []
    for item in nested:
        if isinstance(item, list):
            flat_list.extend(flatten(item))
        else:
            flat_list.append(item)
    return flat_list
```
```

## t09
### A ベースライン (all_pass=True, kind=ok, detail=)
```
```python
def is_balanced(s):
    stack = []
    bracket_map = {')': '(', ']': '[', '}': '{'}
    
    for char in s:
        if char in bracket_map.values():
            stack.append(char)
        elif char in bracket_map.keys():
            if not stack or stack.pop() != bracket_map[char]:
                return False
    return not stack
```
```

## t10
### A ベースライン (all_pass=True, kind=ok, detail=)
```
```python
def rotate_list(nums, k):
    if not nums:
        return []
    k %= len(nums)
    return nums[-k:] + nums[:-k]
```
```

## t11
### A ベースライン (all_pass=False, kind=wrong_output, detail=FAIL::visible::NameError: name 'gcd' is not defined)
```
```python
def gcd_list(nums):
    from functools import reduce
    return reduce(lambda x, y: x * y // gcd(x, y), nums)
```
```
### B UT 1ターン目 (all_pass=False, kind=wrong_output, detail=FAIL::visible::AssertionError: )
```
The bug in the code is that the `gcd` function is not defined. To fix this, you need to implement the greatest common divisor (GCD) function yourself. Here is the corrected code:

```python
def gcd_list(nums):
    from functools import reduce
    from math import gcd
    
    # Calculate the GCD of all numbers in the list
    return reduce(lambda x, y: x * y // gcd(x, y), nums, 1)
```
```
### B UT 2ターン目 (all_pass=False, kind=wrong_output, detail=FAIL::visible::NameError: name 'reduce' is not defined)
```
The bug in the code is that the `reduce` function is being used incorrectly. The `reduce` function should be used to apply a binary function to all elements of an iterable in a cumulative way, but in this case, the function `lambda x, y: x * y // gcd(x, y)` is not correctly calculating the GCD of all numbers in the list. The correct implementation should use the `gcd` function from the `math` module to calculate the GCD of all numbers in the list.

Here is the corrected code:

```python
import math

def gcd_list(nums):
    # Calculate the GCD of all numbers in the list
    return reduce(lambda x, y: x * y // math.gcd(x, y), nums, 1)
```
```
### C 説明のみ (all_pass=False, kind=wrong_output, detail=FAIL::visible::NameError: name 'gcd' is not defined)
```
The provided code defines a function `gcd_list` that calculates the greatest common divisor (GCD) of all integers in a given list `nums`. The function uses the `reduce` function from the `functools` module to iteratively compute the GCD of the list elements. Here's a line-by-line explanation:

1. **Import the `reduce` function from `functools`**: This allows us to use the `reduce` function to apply a binary function (in this case, a lambda function) cumulatively to the items of the list, from left to right, so as to reduce the list to a single value.

2. **Define the function `gcd_list`**: This function takes a single parameter `nums`, which is the list of positive integers.

3. **Use `reduce` to compute the GCD**: The `reduce` function is called with a lambda function that takes two arguments `x` and `y`, and returns the product `x * y` divided by the GCD of `x` and `y`. This lambda function is applied cumulatively to the elements of the list `nums`.

4. **Return the result**: The final result of the GCD computation is returned by the function.

### Comparison with the Problem Statement

The problem statement asks to return the greatest common divisor of all integers in the list `nums`. The function signature is `def gcd_list(nums)`, which is correct. The function correctly computes the GCD of all integers in the list `nums` without using `math.gcd`.

### Corrected Code

The provided code is already correct. Here is the same code in a single `python` code block:

```python
from functools import reduce

def gcd_list(nums):
    from functools import reduce
    return reduce(lambda x, y: x * y // gcd(x, y), nums)
```
```

## t12
### A ベースライン (all_pass=False, kind=wrong_output, detail=FAIL::hidden1::IndexError: string index out of range)
```
```python
def run_length_encode(s):
    result = []
    count = 1
    for i in range(1, len(s)):
        if s[i] == s[i - 1]:
            count += 1
        else:
            result.append((s[i - 1], count))
            count = 1
    result.append((s[-1], count))
    return result
```
```
### B UT 1ターン目 (all_pass=False, kind=wrong_output, detail=FAIL::hidden1::IndexError: string index out of range)
```
The bug in the code is that it incorrectly appends the last character and its count to the result list. The correct implementation should append the last character and its count after the loop completes, not after the loop starts. Here is the corrected code:

```python
def run_length_encode(s):
    result = []
    count = 1
    for i in range(1, len(s)):
        if s[i] == s[i - 1]:
            count += 1
        else:
            result.append((s[i - 1], count))
            count = 1
    result.append((s[-1], count))
    return result
```
```
### B UT 2ターン目 (all_pass=False, kind=wrong_output, detail=FAIL::hidden1::IndexError: string index out of range)
```
The bug in the code is that it incorrectly appends the last character and its count to the result list. The correct implementation should append the last character and its count after the loop completes, not after the loop starts. Here is the corrected code:

```python
def run_length_encode(s):
    result = []
    count = 1
    for i in range(1, len(s)):
        if s[i] == s[i - 1]:
            count += 1
        else:
            result.append((s[i - 1], count))
            count = 1
    result.append((s[-1], count))
    return result
```
```
### C 説明のみ (all_pass=False, kind=exec_fail, detail=PROCESS_ERROR: IndentationError: unexpected indent)
```
The provided code defines a function `run_length_encode` that takes a string `s` as input and returns a list of tuples representing the run-length encoding of the string. Here's a line-by-line explanation:

1. **Initialization**:
   ```python
   result = []
   count = 1
   ```
   - `result` is initialized as an empty list to store the tuples.
   - `count` is initialized to 1 to keep track of the current run length.

2. **Iterate through the string**:
   ```python
   for i in range(1, len(s)):
       if s[i] == s[i - 1]:
           count += 1
       else:
           result.append((s[i - 1], count))
           count = 1
   ```
   - The loop iterates through the string starting from the second character (`i = 1`) to the end (`len(s)`).
   - If the current character `s[i]` is the same as the previous character `s[i - 1]`, the count is incremented.
   - If the current character is different from the previous character, the tuple `(s[i - 1], count)` is appended to the result list, and the count is reset to 1.

3. **Handle the last run**:
   ```python
   result.append((s[-1], count))
   ```
   - After the loop, the last run of the string is appended to the result list.

4. **Return the result**:
   ```python
   return result
   ```

**Comparison with the problem statement**:
- The function correctly encodes the string `s` as run-length encoding.
- It returns a list of tuples, where each tuple contains a character and its run length.
- The function handles an empty string by returning an empty list.

**Corrected Code**:
```python
def run_length_encode(s):
    result = []
    count = 1
    for i in range(1, len(s)):
        if s[i] == s[i - 1]:
            count += 1
        else:
            result.append((s[i - 1], count))
            count = 1
    result.append((s[-1], count))
    return result
```
```
