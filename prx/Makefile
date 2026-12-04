TARGET = lsw1
OBJS = main.o
BUILD_PRX = 1
CFLAGS = -O2 -G0 -Wall -fno-builtin
LDFLAGS = -nostartfiles
LIBS = -lpspuser -lpspkernel
PSPSDK = $(shell psp-config --pspsdk-path)
include $(PSPSDK)/lib/build.mak
