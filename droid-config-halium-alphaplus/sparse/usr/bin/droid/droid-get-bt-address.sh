#!/bin/sh
mkdir -p /var/lib/bluetooth
ADDR=$(/usr/bin/getprop persist.service.bdroid.bdaddr)
[ -n "$ADDR" ] && echo "$ADDR" > /var/lib/bluetooth/board-address
