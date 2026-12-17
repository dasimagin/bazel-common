#if !defined(__clang__) || __clang_major__ != 23
#error Expected Clang 23
#endif

int answer(void) {
  constexpr int value = 42;
  return value;
}
