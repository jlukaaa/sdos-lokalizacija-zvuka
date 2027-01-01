# Prevodjenje i testiranje prenosivog C jezgra na racunaru.
# Projekat za ADSP-21489 (CCES) je u dsp/adsp21489/ i ne prevodi se ovdje.

CC      ?= gcc
CFLAGS  ?= -std=c99 -O2 -Wall -Wextra -Werror -pedantic
LDLIBS  := -lm

JEZGRO  := core/geometrija.c
TESTOVI := tests/test_geometrija.c
BUILD   := build

.PHONY: all test clean

all: $(BUILD)/test_geometrija

$(BUILD)/test_geometrija: $(TESTOVI) $(JEZGRO) core/geometrija.h | $(BUILD)
	$(CC) $(CFLAGS) -Icore $(TESTOVI) $(JEZGRO) -o $@ $(LDLIBS)

$(BUILD):
	mkdir -p $(BUILD)

test: all
	./$(BUILD)/test_geometrija

clean:
	rm -rf $(BUILD)
