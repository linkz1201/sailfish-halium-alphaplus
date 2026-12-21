CC ?= gcc
PKG_CONFIG ?= pkg-config

CFLAGS += -O2 -Wall -Wextra -fPIC $(shell $(PKG_CONFIG) --cflags ngf-plugin libgbinder glib-2.0)
LDLIBS += $(shell $(PKG_CONFIG) --libs libgbinder glib-2.0)

TARGET = libngfd_vibrator-aidl.so

all: $(TARGET)

$(TARGET): src/vibrator_aidl.c
	$(CC) $(CFLAGS) -shared $< -o $@ $(LDLIBS)

clean:
	rm -f $(TARGET)
