CC ?= cc
CFLAGS ?= -std=c11 -O2 -Wall -Wextra -Wpedantic -Werror
CPPFLAGS ?= -Iinclude
BUILD := build
CORE := $(BUILD)/ynifed.o

.PHONY: all test clean sanitize
all: $(BUILD)/ynifed-native

$(BUILD):
	mkdir -p $(BUILD)

$(CORE): src/ynifed.c include/ynifed.h | $(BUILD)
	$(CC) $(CPPFLAGS) $(CFLAGS) -c src/ynifed.c -o $@

$(BUILD)/main.o: src/main.c include/ynifed.h | $(BUILD)
	$(CC) $(CPPFLAGS) $(CFLAGS) -c src/main.c -o $@

$(BUILD)/ynifed-native: $(CORE) $(BUILD)/main.o
	$(CC) $(CFLAGS) $^ -o $@

$(BUILD)/test_native.o: tests/test_native.c include/ynifed.h | $(BUILD)
	$(CC) $(CPPFLAGS) $(CFLAGS) -c tests/test_native.c -o $@

$(BUILD)/test-native: $(CORE) $(BUILD)/test_native.o
	$(CC) $(CFLAGS) $^ -o $@

test: $(BUILD)/ynifed-native $(BUILD)/test-native
	./$(BUILD)/test-native
	./$(BUILD)/ynifed-native validate ../language/examples/ivan-vhs-federation.yni
	./$(BUILD)/ynifed-native trace ../language/examples/ivan-vhs-federation.yni dak pytyliki 2
	./$(BUILD)/ynifed-native validate ../language/examples/systems-foundation-increment.yni
	./$(BUILD)/ynifed-native trace ../language/examples/systems-foundation-increment.yni reaper dak 2

sanitize:
	$(MAKE) clean
	$(MAKE) test CFLAGS='-std=c11 -O1 -g -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined -fno-omit-frame-pointer'

clean:
	rm -rf $(BUILD) native-embedded-nul.yni native-duplicate-limits.yni
