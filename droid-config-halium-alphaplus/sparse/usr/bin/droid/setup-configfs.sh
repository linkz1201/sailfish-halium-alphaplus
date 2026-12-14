#!/bin/sh
if ! mountpoint -q /sys/kernel/config; then
    modprobe configfs 2>/dev/null || true
    mount -t configfs configfs /sys/kernel/config || exit 1
fi
modprobe libcomposite 2>/dev/null || true
n=0; while [ $n -lt 20 ] && [ ! -d /sys/kernel/config/usb_gadget ]; do sleep 0.5; n=$((n+1)); done
[ -d /sys/kernel/config/usb_gadget ] || exit 1
GADGET=/sys/kernel/config/usb_gadget/g1
mkdir -p $GADGET
echo "" > $GADGET/UDC 2>/dev/null || true
rm -f $GADGET/configs/b.1/f* $GADGET/configs/b.1/rndis* $GADGET/configs/b.1/mtp* $GADGET/configs/b.1/ffs* 2>/dev/null || true
mkdir -p $GADGET/strings/0x409
echo -n "0x18D1" > $GADGET/idVendor
echo -n "0xD001" > $GADGET/idProduct
echo -n "LGE-G820UM" > $GADGET/strings/0x409/serialnumber
echo -n "LG Electronics" > $GADGET/strings/0x409/manufacturer
echo -n "LG G8 ThinQ" > $GADGET/strings/0x409/product
mkdir -p $GADGET/functions/rndis.usb0
mkdir -p $GADGET/functions/mtp.gs0
mkdir -p $GADGET/configs/b.1/strings/0x409
echo -n "rndis" > $GADGET/configs/b.1/strings/0x409/configuration
ln -sf $GADGET/functions/rndis.usb0 $GADGET/configs/b.1/rndis.usb0
UDC=$(ls /sys/class/udc | grep -v dummy | head -n 1)
echo "$UDC" > $GADGET/UDC 2>/dev/null || true
exit 0
