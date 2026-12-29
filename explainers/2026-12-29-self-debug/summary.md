# 集計

- 課題数: 12
- A ベースライン: 9/12
- B Self-Debugging UT（最大2ターン）: 9/12
- C Self-Debugging 説明のみ（1ターン）: 9/12

| 課題 | 関数 | A | B(UT) | C(Expl) | Aの失敗種別 |
|---|---|---|---|---|---|
| t01 | count_vowels | PASS | PASS (base(no debug needed or not run)) | PASS (base(no debug needed or not run)) | ok  |
| t02 | is_palindrome | PASS | PASS (base(no debug needed or not run)) | PASS (base(no debug needed or not run)) | ok  |
| t03 | fizzbuzz_list | PASS | PASS (base(no debug needed or not run)) | PASS (base(no debug needed or not run)) | ok  |
| t04 | second_largest | PASS | PASS (base(no debug needed or not run)) | PASS (base(no debug needed or not run)) | ok  |
| t05 | roman_to_int | PASS | PASS (base(no debug needed or not run)) | PASS (base(no debug needed or not run)) | ok  |
| t06 | merge_sorted | PASS | PASS (base(no debug needed or not run)) | PASS (base(no debug needed or not run)) | ok  |
| t07 | word_frequency | FAIL | FAIL (ut2) | FAIL (expl) | wrong_output FAIL::hidden1::AssertionError:  |
| t08 | flatten | PASS | PASS (base(no debug needed or not run)) | PASS (base(no debug needed or not run)) | ok  |
| t09 | is_balanced | PASS | PASS (base(no debug needed or not run)) | PASS (base(no debug needed or not run)) | ok  |
| t10 | rotate_list | PASS | PASS (base(no debug needed or not run)) | PASS (base(no debug needed or not run)) | ok  |
| t11 | gcd_list | FAIL | FAIL (ut2) | FAIL (expl) | exec_fail FAIL::visible::NameError: name 'gcd' is not defined |
| t12 | run_length_encode | FAIL | FAIL (ut2) | FAIL (expl) | exec_fail FAIL::hidden1::IndexError: string index out of range |
