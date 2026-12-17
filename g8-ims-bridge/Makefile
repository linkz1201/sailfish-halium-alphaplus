CC ?= gcc

GBINDER_INC  := -I/usr/include/gbinder
GLIBUTIL_INC := -I/usr/include/gutil
GLIB_INC     := -I/usr/include/glib-2.0 -I/usr/lib64/glib-2.0/include

CFLAGS += -O2 -Wall -Wextra $(GBINDER_INC) $(GLIBUTIL_INC) $(GLIB_INC)
LDLIBS += -lgbinder -lglibutil -lglib-2.0

all: g8-ims-bridge

g8-ims-bridge: src/ims_bridge.c
	$(CC) $(CFLAGS) $< -o $@ $(LDLIBS)

clean:
	rm -f g8-ims-bridge
