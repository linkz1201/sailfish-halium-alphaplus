#include <gbinder.h>
#include <glib.h>
#include <stdio.h>

static gboolean check_service(GBinderServiceManager *sm,
                              const char *fqname,
                              const char *iface,
                              const char *instance) {
    int status = -999;
    char *full_name = g_strdup_printf("%s/%s", fqname, instance);
    GBinderRemoteObject *obj = gbinder_servicemanager_get_service_sync(sm, full_name, &status);
    g_free(full_name);

    if (!obj) {
        g_printerr("No se obtuvo %s/%s (status=%d)\n", fqname, instance, status);
        return FALSE;
    }

    GBinderClient *client = gbinder_client_new(obj, iface);
    GBinderLocalRequest *req = gbinder_client_new_request2(client, 1);
    GBinderWriter writer;
    gbinder_local_request_init_writer(req, &writer);
    gbinder_writer_append_int32(&writer, 0);

    int tx_oneway = gbinder_client_transact_sync_oneway(client, 1, req);

    g_print("[%s/%s] iface=%s tx_oneway=%d\n",
            fqname, instance, iface, tx_oneway);

    gbinder_local_request_unref(req);
    gbinder_client_unref(client);
    return (tx_oneway == 0);
}

int main(void) {
    GBinderServiceManager *sm = gbinder_servicemanager_new("/dev/hwbinder");
    if (!sm) {
        g_printerr("Error al abrir /dev/hwbinder via gbinder\n");
        return 1;
    }

    gboolean ok_vss = check_service(
        sm,
        "vendor.lge.hardware.vss_ims@1.0::IVssIms",
        "vendor.lge.hardware.vss_ims@1.0::IVssIms",
        "default");

    gboolean ok_ims = check_service(
        sm,
        "vendor.qti.hardware.radio.ims@1.6::IImsRadio",
        "vendor.qti.hardware.radio.ims@1.0::IImsRadio",
        "imsradio0");

    gbinder_servicemanager_unref(sm);
    return (ok_vss && ok_ims) ? 0 : 2;
}
