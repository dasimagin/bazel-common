#if !defined(__clang__) || __clang_major__ != EXPECTED_CLANG_MAJOR
#error Unexpected Clang version
#endif

int answer(void) {
  constexpr int value = 42;
  return value;
}
