CC ?= cc
CFLAGS ?= -std=c11 -O2 -Wall -Wextra -Wpedantic -Werror
CPPFLAGS ?= -Iinclude
BUILD := build
CORE := $(BUILD)/ynifed.o
DB_CORE := $(BUILD)/ynifed_db.o

.PHONY: all test clean sanitize
all: $(BUILD)/ynifed-native $(BUILD)/ynifed-db

$(BUILD):
	mkdir -p $(BUILD)

$(CORE): src/ynifed.c include/ynifed.h | $(BUILD)
	$(CC) $(CPPFLAGS) $(CFLAGS) -c src/ynifed.c -o $@

$(BUILD)/main.o: src/main.c include/ynifed.h | $(BUILD)
	$(CC) $(CPPFLAGS) $(CFLAGS) -c src/main.c -o $@

$(BUILD)/ynifed-native: $(CORE) $(BUILD)/main.o
	$(CC) $(CFLAGS) $^ -o $@

$(DB_CORE): ynifed_db/src/ynifed_db.c ynifed_db/include/ynifed_db.h | $(BUILD)
	$(CC) -Iynifed_db/include $(CFLAGS) -c ynifed_db/src/ynifed_db.c -o $@

$(BUILD)/ynifed-db-main.o: ynifed_db/src/main.c ynifed_db/include/ynifed_db.h | $(BUILD)
	$(CC) -Iynifed_db/include $(CFLAGS) -c ynifed_db/src/main.c -o $@

$(BUILD)/ynifed-db: $(DB_CORE) $(BUILD)/ynifed-db-main.o
	$(CC) $(CFLAGS) $^ -o $@

$(BUILD)/test_native.o: tests/test_native.c include/ynifed.h | $(BUILD)
	$(CC) $(CPPFLAGS) $(CFLAGS) -c tests/test_native.c -o $@

$(BUILD)/test-native: $(CORE) $(BUILD)/test_native.o
	$(CC) $(CFLAGS) $^ -o $@

$(BUILD)/test_ynifed_db.o: ynifed_db/tests/test_ynifed_db.c ynifed_db/include/ynifed_db.h | $(BUILD)
	$(CC) -Iynifed_db/include $(CFLAGS) -c ynifed_db/tests/test_ynifed_db.c -o $@

$(BUILD)/test-ynifed-db: $(DB_CORE) $(BUILD)/test_ynifed_db.o
	$(CC) $(CFLAGS) $^ -o $@

test: $(BUILD)/ynifed-native $(BUILD)/test-native $(BUILD)/ynifed-db $(BUILD)/test-ynifed-db
	./$(BUILD)/test-native
	./$(BUILD)/ynifed-native validate ../language/examples/ivan-vhs-federation.yni
	./$(BUILD)/ynifed-native trace ../language/examples/ivan-vhs-federation.yni dak pytyliki 2
	./$(BUILD)/test-ynifed-db
	./$(BUILD)/ynifed-db validate ../database/examples/portfolio.ynq
	./$(BUILD)/ynifed-db run ../database/examples/portfolio.ynq

sanitize:
	$(MAKE) clean
	$(MAKE) test CFLAGS='-std=c11 -O1 -g -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined -fno-omit-frame-pointer'

clean:
	rm -rf $(BUILD) native-embedded-nul.yni native-duplicate-limits.yni
